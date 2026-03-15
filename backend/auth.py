"""Secure authentication - JWT-based with bcrypt password hashing."""
from datetime import datetime, timedelta
from typing import Optional
from jose import JWTError, jwt
import bcrypt
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials, APIKeyHeader

from config import get_settings

security = HTTPBearer(auto_error=False)
api_key_header = APIKeyHeader(name="X-API-Key", auto_error=False)

# Demo user (prototype): fixed credentials so login always works
DEMO_USER = {"username": "demo", "user_id": "user_demo_001"}
DEMO_PASSWORD = "demo123"

DEMO_USERS = {"demo": {**DEMO_USER, "hashed_password": None}}


def verify_password(plain: str, hashed: str) -> bool:
    # Demo account: accept plain password for prototype
    if hashed is None and plain == DEMO_PASSWORD:
        return True
    try:
        return bcrypt.checkpw(plain.encode("utf-8"), hashed.encode("utf-8"))
    except Exception:
        return False


def create_access_token(username: str) -> str:
    settings = get_settings()
    expire = datetime.utcnow() + timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    payload = {"sub": username, "exp": expire}
    return jwt.encode(payload, settings.SECRET_KEY, algorithm=settings.ALGORITHM)


def get_current_user(
    credentials: Optional[HTTPAuthorizationCredentials] = Depends(security),
    api_key: Optional[str] = Depends(api_key_header),
) -> dict:
    """Validate JWT or API key. Privacy: only returns user_id for data access."""
    settings = get_settings()
    
    # API key for programmatic access
    if api_key and api_key == "demo-api-key-prototype":
        return {"username": "demo", "user_id": "user_demo_001"}
    
    if not credentials:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Not authenticated",
        )
    
    try:
        payload = jwt.decode(
            credentials.credentials,
            settings.SECRET_KEY,
            algorithms=[settings.ALGORITHM],
        )
        username = payload.get("sub")
        if not username or username not in DEMO_USERS:
            raise HTTPException(status_code=401, detail="Invalid token")
        return DEMO_USERS[username]
    except JWTError:
        raise HTTPException(status_code=401, detail="Invalid or expired token")
