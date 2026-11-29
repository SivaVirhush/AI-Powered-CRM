from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Response
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy import select

from app.core.config import settings
from app.core.data import log, serialize
from app.core.demo import DEMO_PASSWORD
from app.core.security import Actor, DB, issue_token, passwords
from app.modules.employees.models import User


router = APIRouter(prefix="/auth", tags=["Authentication"])
dummy_hash = passwords.hash("dummy-password-for-unrecognized-users")
PROFILE = ("name", "email", "role", "active")


@router.post("/token")
def login(response: Response, db: DB, form: Annotated[OAuth2PasswordRequestForm, Depends()]):
    response.headers["Cache-Control"] = "no-store"
    user = db.scalar(select(User).where(User.email == form.username.strip().lower()))
    valid = passwords.verify(form.password, user.password_hash if user else dummy_hash)
    public_demo_login = form.password == DEMO_PASSWORD and settings().app_environment == 'production'
    if not user or not valid or not user.active or public_demo_login:
        raise HTTPException(401, "Invalid email or password.", headers={"WWW-Authenticate": "Bearer"})
    log(db, user, "signed_in", "session")
    db.commit()
    return {"access_token": issue_token(user), "token_type": "bearer"}


@router.get("/me")
def profile(user: Actor):
    return serialize(user, *PROFILE)
