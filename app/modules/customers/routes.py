from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.database import get_db
from app.modules.customers.models import Customer


router = APIRouter(prefix="/customers", tags=["Customers"])


@router.post("")
def add_customer(payload: dict, db: Session = Depends(get_db)):
    existing = db.query(Customer).filter(Customer.id_number == payload.get("id_number")).first()
    if existing:
        return existing
    cust = Customer(**payload)
    db.add(cust)
    db.commit()
    db.refresh(cust)
    return cust


@router.get("/{customer_id}")
def get_customer(customer_id: str, db: Session = Depends(get_db)):
    cust = db.query(Customer).get(customer_id)
    if not cust:
        raise HTTPException(404, detail="Customer not found")
    return cust