from datetime import datetime, timedelta, timezone
from enum import StrEnum
from typing import Annotated

import jwt
from fastapi import Depends, HTTPException
from fastapi.security import OAuth2PasswordBearer
from pwdlib import PasswordHash
from sqlalchemy.orm import Session

from app.core.config import settings
from app.database.session import get_db
from app.modules.employees.models import User


class Role(StrEnum):
    ADMIN = "admin"
    SALES = "sales"
    SUPPORT = "support"


passwords = PasswordHash.recommended()
oauth2 = OAuth2PasswordBearer(tokenUrl="/api/auth/token")
DB = Annotated[Session, Depends(get_db)]
ISSUER = "ai-powered-crm"


def issue_token(user: User) -> str:
    now = datetime.now(timezone.utc)
    return jwt.encode(
        {"sub": str(user.id), "ver": user.auth_version, "iss": ISSUER, "iat": now,
         "exp": now + timedelta(minutes=settings().token_minutes)},
        settings().jwt_secret, algorithm="HS256",
    )


def current_user(db: DB, token: Annotated[str, Depends(oauth2)]) -> User:
    invalid = HTTPException(401, "Please sign in again.", headers={"WWW-Authenticate": "Bearer"})
    try:
        claims = jwt.decode(token, settings().jwt_secret, algorithms=["HS256"], issuer=ISSUER,
                            options={"require": ["sub", "ver", "iss", "iat", "exp"]})
        user = db.get(User, int(claims["sub"]))
    except (jwt.InvalidTokenError, ValueError):
        raise invalid
    if not user or not user.active or user.auth_version != claims["ver"]:
        raise invalid
    return user


Actor = Annotated[User, Depends(current_user)]


def allow(*roles: Role):
    def check(user: Actor) -> User:
        if user.role not in (Role.ADMIN, *roles):
            raise HTTPException(403, "Your role does not have access to this workspace.")
        return user
    return check
