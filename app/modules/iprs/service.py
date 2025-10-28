import io
import pandas as pd
import asyncio
import httpx
import logging
from datetime import datetime
from fastapi import UploadFile, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy.exc import SQLAlchemyError

from app.modules.iprs.models import IPRSResult
from app.modules.customers.models import Customer
from app.config import settings

# =============================================================
# Logger setup
# =============================================================
logger = logging.getLogger("iprs_service")
logger.setLevel(logging.INFO)
if not logger.handlers:
    handler = logging.StreamHandler()
    formatter = logging.Formatter("[%(asctime)s] %(levelname)s: %(message)s")
    handler.setFormatter(formatter)
    logger.addHandler(handler)

# =============================================================
# Global token cache + lock
# =============================================================
_iprs_token = None
_token_lock = asyncio.Lock()

# =============================================================
# Authenticate and get IPRS token
# =============================================================
async def get_iprs_token(force_refresh=False):
    global _iprs_token
    async with _token_lock:
        if _iprs_token and not force_refresh:
            return _iprs_token

        payload = {"username": settings.JUBIUSER, "password": settings.JUBIPASS}
        headers = {"Accept": "application/json"}

        async with httpx.AsyncClient(timeout=30) as client:
            try:
                resp = await client.post(settings.auth_url, json=payload, headers=headers)
                if settings.log_requests:
                    logger.info(f"Auth Request → {settings.auth_url} payload={payload}")
                    logger.info(f"Auth Response: {resp.status_code} {resp.text}")

                if resp.status_code != 200:
                    raise HTTPException(status_code=500, detail=f"IPRS auth failed: {resp.status_code}")

                data = resp.json()
                token = data.get("accessToken")
                if not token:
                    raise HTTPException(status_code=500, detail="No accessToken returned from IPRS auth")

                _iprs_token = token
                return token

            except Exception as e:
                logger.error(f"IPRS authentication error: {str(e)}")
                raise HTTPException(status_code=500, detail=f"IPRS auth error: {str(e)}")


# =============================================================
# Call IPRS/KRA API with retry & backoff
# =============================================================
async def call_external_api_async(id_number: str, nationality: str, max_retries=3, backoff_factor=1.5):
    global _iprs_token
    id_number = str(id_number).strip()
    nationality = nationality.strip().lower()

    for attempt in range(max_retries):
        try:
            token = await get_iprs_token(force_refresh=(attempt > 0))
            headers = {"Authorization": f"Bearer {token}", "Accept": "application/json"}

            if nationality in ["kenya", "ke", "kenyan"]:
                url = settings.iprs_url
                method = "POST"
                payload = {"identifier": "ID_NUMBER", "value": id_number}
            else:
                if id_number.isdigit():
                    url = f"{settings.kra_url}?typeOfTaxpayer=NKE&taxpayerID={id_number}"
                elif id_number[0].isalpha():
                    url = f"{settings.kra_url}?typeOfTaxpayer=NKENR&taxpayerID={id_number}"
                else:
                    return {"status": "failed", "reason": "Invalid ID format", "raw": None}
                method = "GET"
                payload = None

            async with httpx.AsyncClient(timeout=30) as client:
                resp = await (client.post(url, json=payload, headers=headers)
                              if method == "POST" else client.get(url, headers=headers))

            if settings.log_requests:
                logger.info(f"API Request → {method} {url} payload={payload}")
                logger.info(f"API Response: {resp.status_code} {resp.text}")

            # Retry on expired token
            if resp.status_code == 401 and attempt == 0:
                logger.warning("Token expired, refreshing...")
                continue

            if resp.status_code != 200:
                return {"status": "failed", "reason": f"HTTP {resp.status_code}", "raw": resp.text}

            return {"status": "success", "data": resp.json()}

        except (httpx.RequestError, httpx.HTTPStatusError) as e:
            wait_time = backoff_factor ** attempt
            logger.warning(f"API call failed for {id_number}, attempt {attempt+1}/{max_retries}, retrying in {wait_time}s → {e}")
            await asyncio.sleep(wait_time)

    return {"status": "failed", "reason": "Max retries reached", "raw": None}


# =============================================================
# Process Excel Upload
# =============================================================
async def process_excel_upload(file: UploadFile, db: Session):
    """Reads Excel, inserts/updates customers, calls IPRS, and saves results."""
    try:
        contents = await file.read()
        df = pd.read_excel(io.BytesIO(contents))
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Failed to read Excel file: {str(e)}")

    df.columns = df.columns.str.strip().str.lower().str.replace(" ", "_")
    required = {"id_number", "firstname", "surname", "nationality", "contract_number"}
    if not required.issubset(df.columns):
        raise HTTPException(status_code=400, detail=f"Excel must contain columns: {', '.join(required)}")

    semaphore = asyncio.Semaphore(settings.max_concurrency)

    async def process_row(row):
        async with semaphore:
            try:
                id_number = str(row["id_number"]).strip()
                nationality = str(row["nationality"]).strip()
                contract_number = str(row["contract_number"]).strip()
                firstname = str(row["firstname"]).strip().upper()
                surname = str(row["surname"]).strip().upper()
                customer_type = str(row.get("status", "")).strip()
                dob = str(row.get("date_of_birth", "")).strip()
                gender = str(row.get("gender", "")).strip()
                tax_number = str(row.get("tax_number", "")).strip()

                # =============================================================
                # 1️⃣ Insert or update customer
                # =============================================================
                customer = db.query(Customer).filter(Customer.id_number == id_number).first()
                if customer:
                    customer.firstname = firstname or customer.firstname
                    customer.surname = surname or customer.surname
                    customer.nationality = nationality or customer.nationality
                    customer.contract_number = contract_number or customer.contract_number
                    customer.customer_type = customer_type or customer.customer_type
                    customer.date_of_birth = dob or customer.date_of_birth
                    customer.gender = gender or customer.gender
                    customer.tax_number = tax_number or customer.tax_number
                else:
                    customer = Customer(
                        firstname=firstname,
                        surname=surname,
                        id_number=id_number,
                        nationality=nationality,
                        contract_number=contract_number,
                        customer_type=customer_type,
                        date_of_birth=dob,
                        tax_number=tax_number,
                        gender=gender
                    )
                    db.add(customer)

                db.commit()
                db.refresh(customer)

                # =============================================================
                # 2️⃣ Call IPRS external API
                # =============================================================
                api_response = await call_external_api_async(id_number, nationality)
                if api_response["status"] == "failed":
                    return {
                        "customer_id": customer.id,
                        "id_number": id_number,
                        "status": "failed",
                        "reason": api_response["reason"]
                    }

                data = api_response["data"].get("data", {}) or {}

                # =============================================================
                # 3️⃣ Calculate match & validity (idNumber ↔ id_number, surname ↔ surname)
                # =============================================================
                iprs_id = str(data.get("idNumber") or "").strip()
                iprs_surname = (data.get("surname") or "").strip().upper()

                id_match = iprs_id == id_number
                surname_match = iprs_surname == surname

                if id_match and surname_match:
                    match_score = 100
                elif id_match or surname_match:
                    match_score = 80
                else:
                    match_score = 50

                valid = match_score >= 80

                # =============================================================
                # 4️⃣ Insert into iprs_result
                # =============================================================
                iprs_result = IPRSResult(
                    customer_id=customer.id,
                    iprs_full_name=f"{data.get('otherName', '')} {iprs_surname}".strip(),
                    iprs_id_number=iprs_id or id_number,
                    iprs_dob=data.get("dateOfBirth"),
                    iprs_gender=data.get("gender"),
                    match_score=match_score,
                    valid=valid,
                    raw_response=data,
                    created_at=datetime.utcnow(),
                )
                db.add(iprs_result)
                db.commit()

                return {
                    "customer_id": str(customer.id),
                    "id_number": id_number,
                    "match_score": match_score,
                    "valid": valid,
                    "status": "success"
                }

            except SQLAlchemyError as db_err:
                db.rollback()
                logger.error(f"Database error for {row.get('contract_number')}: {db_err}")
                return {
                    "customer_id": None,
                    "id_number": row.get("id_number"),
                    "status": "failed",
                    "reason": str(db_err)
                }

            except Exception as e:
                db.rollback()
                logger.error(f"Error processing {row.get('contract_number')}: {e}")
                return {
                    "customer_id": None,
                    "id_number": row.get("id_number"),
                    "status": "failed",
                    "reason": str(e)
                }

    results = await asyncio.gather(*(process_row(row) for _, row in df.iterrows()))
    return results
