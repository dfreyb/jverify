from fastapi import APIRouter, UploadFile, File, Depends, HTTPException
from sqlalchemy.orm import Session
from app.database import get_db
from app.modules.iprs.service import process_excel_upload

router = APIRouter(prefix="/iprs", tags=["IPRS"])

@router.post("/process")
async def upload_excel(file: UploadFile = File(...), db: Session = Depends(get_db)):
    """
    Upload Excel file for screening via IPRS / Alien / Passport routes.
    Automatically stores results in database and returns a summary.
    """
    try:
        results = await process_excel_upload(file, db)
        return {
            "total_records": len(results),
            "success": len([r for r in results if r["status"] == "success"]),
            "failed": len([r for r in results if r["status"] == "failed"]),
            "results": results
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
