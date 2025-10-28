from fastapi import Depends
from sqlalchemy.orm import Session
from app.database import get_db
from app.modules.auth.service import get_current_user_from_token
from app.modules.auth.models import User
from fastapi import HTTPException, status

def get_current_user(token_data: dict = Depends(get_current_user_from_token), db: Session = Depends(get_db)):
    user = db.query(User).filter(User.email == token_data["sub"]).first()
    if not user or not user.status:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Unauthorized")
    return user
