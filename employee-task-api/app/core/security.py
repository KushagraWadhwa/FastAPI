from pwdlib import PasswordHash
import jwt
import os
from datetime import timezone, datetime, timedelta

from app.core.exceptions import AuthenticationError

import secrets
import hashlib

def hash_password(plain_password):
    return PasswordHash.recommended().hash(plain_password)

def verify_password(plain_password, stored_hash):
    return PasswordHash.recommended().verify(plain_password, stored_hash)

def create_access_token(userId):
    JWT_KEY = os.getenv("JWT_SECRET_KEY")

    if not JWT_KEY:
        raise RuntimeError("JWT_SECRET_KEY is not configured")

    expires_at = datetime.now(timezone.utc) + timedelta(minutes=15)

    claims = {
        "sub": str(userId),
        "exp": expires_at,
        "type": "access",
    }

    return jwt.encode(claims, JWT_KEY, algorithm="HS256")

def validate_access_token(token):
    JWT_KEY = os.getenv("JWT_SECRET_KEY")
    
    if not JWT_KEY:
        raise RuntimeError("JWT_SECRET_KEY is not configured")

    try:
        claims = jwt.decode(
            token,
            JWT_KEY,
            algorithms=["HS256"],
            options={"require": ["sub", "exp", "type"]},
        )
    except jwt.InvalidTokenError as exc:
        raise AuthenticationError("Invalid or expired access token") from exc

    if claims.get("type") != "access":
        raise AuthenticationError("Invalid access token")

    return claims

def generate_refresh_token():
    return secrets.token_urlsafe(32)

def hash_refresh_token(token):
    return hashlib.sha256(token.encode("utf-8")).hexdigest()