from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.database import get_db
from app.modules.lexisnexis.models import LexisNexisResult
from app.modules.lexisnexis.schemas import LexisRequest, LexisResponse
from app.modules.lexisnexis.service import call_lexis_api


router = APIRouter(prefix="/lexisnexis", tags=["LexisNexis"])


@router.post("/verify", response_model=LexisResponse)
async def verify_lexis(payload: LexisRequest, db: Session = Depends(get_db)):
    api_response = await call_lexis_api(payload.full_name)
    valid = not api_response["match_found"]


    lex_result = LexisNexisResult(
    customer_id=payload.customer_id,
    match_found=api_response["match_found"],
    risk_level=api_response["risk_level"],
    valid=valid,
    raw_response=api_response
    )
    db.add(lex_result)
    db.commit()
    db.refresh(lex_result)


    return LexisResponse(
    customer_id=payload.customer_id,
    match_found=api_response["match_found"],
    risk_level=api_response["risk_level"],
    valid=valid
    )