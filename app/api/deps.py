from fastapi import Depends
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.orm import Session

from app.core.exceptions import AppException
from app.core.security import decode_token
from app.db.database import get_db
from app.models.user import User

bearer_scheme = HTTPBearer()


def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(bearer_scheme),
    db: Session = Depends(get_db),
) -> User:
    payload = decode_token(credentials.credentials)
    if not payload or payload.get("type") != "access":
        raise AppException(401, "Invalid or expired access token")

    user = db.query(User).filter(User.id == payload.get("sub")).first()
    if not user:
        raise AppException(401, "User not found")
    if not user.is_active:
        raise AppException(403, "User account is inactive")
    return user
