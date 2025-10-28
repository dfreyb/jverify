from pydantic import BaseModel
from typing import Optional
from datetime import date


class IPRSVerifyRequest(BaseModel):
    customer_id: str
    id_number: str
    full_name: str


class IPRSVerifyResponse(BaseModel):
    customer_id: str
    valid: bool
    match_score: int
    iprs_full_name: Optional[str]
    iprs_id_number: Optional[str]