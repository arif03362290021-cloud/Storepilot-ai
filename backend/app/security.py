from datetime import datetime, timedelta, timezone
import secrets
import jwt
from argon2 import PasswordHasher
from fastapi import Depends, HTTPException, Request
from sqlalchemy.orm import Session
from .config import settings
from .database import get_db
from . import models

password_hash = PasswordHasher()
COOKIE_NAME = "storepilot_session"

def hash_password(password: str) -> str:
    return password_hash.hash(password)

def verify_password(password: str, hashed: str) -> bool:
    try: return password_hash.verify(hashed, password)
    except Exception: return False

def create_token(user_id: int) -> str:
    if len(settings.jwt_secret) < 32:
        raise RuntimeError("JWT_SECRET must contain at least 32 characters. Generate a random secret before starting the server.")
    now = datetime.now(timezone.utc)
    return jwt.encode({"sub": str(user_id), "iat": now, "exp": now + timedelta(minutes=settings.access_token_minutes), "jti": secrets.token_urlsafe(12)}, settings.jwt_secret, algorithm="HS256")

def set_session_cookie(response, token: str):
    response.set_cookie(COOKIE_NAME, token, httponly=True, secure=settings.cookie_secure, samesite=settings.cookie_samesite, max_age=settings.access_token_minutes*60, path="/")

def get_current_user(request: Request, db: Session = Depends(get_db)) -> models.User:
    token = request.cookies.get(COOKIE_NAME)
    if not token: raise HTTPException(401, "Please sign in to continue.")
    try:
        payload = jwt.decode(token, settings.jwt_secret, algorithms=["HS256"], options={"require": ["exp", "iat", "sub"]})
        user_id = int(payload["sub"])
    except (jwt.PyJWTError, ValueError, KeyError):
        raise HTTPException(401, "Your session is invalid or expired. Please sign in again.")
    user = db.get(models.User, user_id)
    if not user: raise HTTPException(401, "Account no longer exists. Please sign in again.")
    return user
