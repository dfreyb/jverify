from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.database import get_db
from app.modules.kra.models import KRAResult
from app.modules.kra.schemas import KRARequest, KRAResponse
from app.modules.kra.service import call_kra_api


router = APIRouter(prefix="/kra", tags=["KRA"])


@router.post("/verify", response_model=KRAResponse)
async def verify_kra(payload: KRARequest, db: Session = Depends(get_db)):
    api_response = await call_kra_api(payload.kra_pin)
    valid = api_response["kra_name"].lower() == payload.full_name.lower()


    kra_result = KRAResult(
    customer_id=payload.customer_id,
    kra_pin=api_response["kra_pin"],
    kra_name=api_response["kra_name"],
    valid=valid,
    raw_response=api_response
    )
    db.add(kra_result)
    db.commit()
    db.refresh(kra_result)
    return KRAResponse(
    customer_id=payload.customer_id,
    valid=valid,
    kra_name=api_response["kra_name"],
    kra_pin=api_response["kra_pin"]
    )