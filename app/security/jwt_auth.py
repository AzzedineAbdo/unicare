import os
import time

import jwt
from fastapi import Header, HTTPException
from app.database.dynamo import USERS_TABLE, resource
from app.dependencies.dev_user import CurrentUser
from app.security import ratelimit
# LOCAL TEST SECRET ONLY. Real deployment uses the IdP's public keys.
SECRET = os.environ.get("UNICARE_JWT_SECRET", "local-test-secret-change-me-32-bytes-min")
ISSUER = "unicare-local-idp"
AUDIENCE = "unicare-api"

# Local stand-in for the Users table: role is read HERE by sub, never from the token
USERS = {
    "stu-1": "student",
    "stu-2": "student",
    "staff-1": "staff",
    "admin-1": "admin",
}


def make_token(sub: str, ttl: int = 900) -> str:
    now = int(time.time())
    return jwt.encode(
        {"sub": sub, "iss": ISSUER, "aud": AUDIENCE, "iat": now, "exp": now + ttl},
        SECRET,
        algorithm="HS256",
    )


def get_current_user(authorization: str = Header(...)) -> CurrentUser:
    if not authorization.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="Unauthorized")
    token = authorization[7:]
    try:
        claims = jwt.decode(
            token,
            SECRET,
            algorithms=["HS256"],
            issuer=ISSUER,
            audience=AUDIENCE,
            options={"require": ["exp", "iss", "aud", "sub"]},
        )
    except jwt.PyJWTError:
        raise HTTPException(status_code=401, detail="Unauthorized")
    item = resource().Table(USERS_TABLE).get_item(Key={"sub": claims["sub"]}).get("Item")
    role = item["role"] if item else None
    if role is None:
        raise HTTPException(status_code=401, detail="Unauthorized")
    ratelimit.check(claims["sub"])
    return CurrentUser(sub=claims["sub"], role=role)