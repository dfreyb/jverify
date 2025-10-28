import io
import pandas as pd
from fastapi import UploadFile, HTTPException
from app.modules.iprs.service import process_iprs_check

async def process_excel_upload(file: UploadFile):
    if not file.filename.endswith((".xlsx", ".xls")):
        raise HTTPException(status_code=400, detail="Invalid file format. Only .xlsx or .xls allowed")

    try:
        contents = await file.read()
        df = pd.read_excel(io.BytesIO(contents))
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Failed to read Excel: {str(e)}")

    required_columns = {"id_number", "nationality"}
    if not required_columns.issubset(set(df.columns.str.lower())):
        raise HTTPException(status_code=400, detail=f"Excel must contain columns: {', '.join(required_columns)}")

    results = []
    for _, row in df.iterrows():
        record = {
            "id_number": str(row["id_number"]).strip(),
            "nationality": str(row["nationality"]).strip(),
        }
        try:
            response = process_iprs_check(record)
            results.append({
                "id_number": record["id_number"],
                "nationality": record["nationality"],
                "status": "success",
                "response": response,
            })
        except Exception as e:
            results.append({
                "id_number": record["id_number"],
                "nationality": record["nationality"],
                "status": "error",
                "error": str(e),
            })
    return results
