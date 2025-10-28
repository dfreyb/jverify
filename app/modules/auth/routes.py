from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.database import get_db
from app.modules.auth.models import User
from app.core.security import create_access_token
import datetime
from pydantic import BaseModel
from app.core.dependencies import get_current_user


router = APIRouter(prefix="/auth", tags=["Auth"])

class AuthorizeUserRequest(BaseModel):
    email: str

@router.post("/handshake/check")
def authorize_user(request: AuthorizeUserRequest, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.email == request.email).first()
    if not user:
        raise HTTPException(status_code=401, detail="Unauthorized: User not found")
    if not user.status:
        raise HTTPException(status_code=401, detail="Unauthorized: Inactive user")

    token_data = {
        "sub": user.email,
        "user_id": str(user.id),
        "role": user.role,
        "full_name": user.full_name,
    }
    token = create_access_token(data=token_data)

    return {"access_token": token, "token_type": "bearer", **token_data}



@router.get("/users/me")
def read_current_user(user: User = Depends(get_current_user)):
    return user