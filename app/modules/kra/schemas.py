from pydantic import BaseModel


class KRARequest(BaseModel):
    customer_id: str
    kra_pin: str
    full_name: str


class KRAResponse(BaseModel):
    customer_id: str
    valid: bool
    kra_name: str
    kra_pin: str