import os

from pathlib import Path
from datetime import datetime, timezone, timedelta

from dotenv import load_dotenv

import jwt

from jwt.exceptions import InvalidTokenError

from pwdlib import PasswordHash


# Locate project root
BASE_DIR = Path(__file__).resolve().parents[2]

# Load environment variables
load_dotenv(BASE_DIR / ".env")


# Read JWT configuration
JWT_SECRET_KEY = os.getenv("JWT_SECRET_KEY")

JWT_ALGORITHM = os.getenv(
    "JWT_ALGORITHM",
    "HS256"
)

ACCESS_TOKEN_EXPIRE_MINUTES = int(
    os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", "30")
)


# Ensure secret exists
if not JWT_SECRET_KEY:
    raise RuntimeError(
        "JWT_SECRET_KEY is missing from the .env file."
    )


# Initialize password hashing
password_hash = PasswordHash.recommended()


# =========================================
# PASSWORD VERIFICATION
# =========================================

def verify_password(
    plain_password: str,
    hashed_password: str
) -> bool:

    return password_hash.verify(
        plain_password,
        hashed_password
    )

def get_password_hash(password: str) -> str:

    return password_hash.hash(password)
# =========================================
# CREATE JWT ACCESS TOKEN
# =========================================

def create_access_token(user_id: int) -> str:

    current_time = datetime.now(timezone.utc)

    expiration_time = (
        current_time
        + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    )

    payload = {
        "sub": str(user_id),
        "iat": current_time,
        "exp": expiration_time,
        "typ": "access"
    }

    encoded_token = jwt.encode(
        payload,
        JWT_SECRET_KEY,
        algorithm=JWT_ALGORITHM
    )

    return encoded_token


# =========================================
# VERIFY JWT ACCESS TOKEN
# =========================================

def decode_access_token(token: str):

    try:

        payload = jwt.decode(
            token,
            JWT_SECRET_KEY,
            algorithms=[JWT_ALGORITHM]
        )

        # Verify token type
        if payload.get("typ") != "access":
            return None

        # Retrieve user ID
        user_id = payload.get("sub")

        if not isinstance(user_id, str):
            return None

        return int(user_id)

    except (InvalidTokenError, ValueError, TypeError):

        return None