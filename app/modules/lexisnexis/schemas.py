from pydantic import BaseModel


class LexisRequest(BaseModel):
    customer_id: str
    full_name: str


class LexisResponse(BaseModel):
    customer_id: str
    match_found: bool
    risk_level: str
    valid: bool