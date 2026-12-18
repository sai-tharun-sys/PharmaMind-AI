from typing import Annotated

from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
    status
)

from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials

from sqlalchemy.orm import Session

from app.database.session import get_db

from app.models.user import User
from app.schemas.auth import (
    LoginRequest,
    TokenResponse,
    CurrentUserResponse,
    RegisterRequest,
    RegisterResponse
)
from app.core.security import get_password_hash

from sqlalchemy.exc import IntegrityError

from app.schemas.auth import (
    LoginRequest,
    TokenResponse,
    CurrentUserResponse
)

from app.core.security import (
    verify_password,
    create_access_token,
    decode_access_token,
    ACCESS_TOKEN_EXPIRE_MINUTES
)


# Create authentication router
router = APIRouter(
    prefix="/auth",
    tags=["Authentication"]
)


# Require Bearer tokens for protected endpoints
bearer_scheme = HTTPBearer(
    auto_error=False
)

# =========================================
# ENDPOINT 0: USER REGISTRATION
# =========================================

@router.post(
    "/register",
    response_model=RegisterResponse,
    status_code=status.HTTP_201_CREATED
)
def register(
    request: RegisterRequest,
    db: Session = Depends(get_db)
):

    # Check whether username already exists
    existing_user = (
        db.query(User)
        .filter(User.username == request.username)
        .first()
    )

    if existing_user:

        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Username already exists."
        )

    # Hash the password
    hashed_password = get_password_hash(
        request.password
    )

    # Create new researcher account
    new_user = User(
        username=request.username,
        hashed_password=hashed_password,
        role="researcher",
        is_active=True
    )

    try:

        db.add(new_user)

        db.commit()

        db.refresh(new_user)

    except IntegrityError:

        db.rollback()

        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Username already exists."
        )

    except Exception:

        db.rollback()

        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Could not register user."
        )

    return RegisterResponse(
        user_id=new_user.user_id,
        username=new_user.username,
        role=new_user.role,
        is_active=new_user.is_active
    )
# =========================================
# ENDPOINT 1: LOGIN
# =========================================

@router.post(
    "/login",
    response_model=TokenResponse
)
def login(
    request: LoginRequest,
    db: Session = Depends(get_db)
):

    # Find user in PostgreSQL
    user = (
        db.query(User)
        .filter(User.username == request.username)
        .first()
    )

    # Verify credentials
    if user is None or not verify_password(
        request.password,
        user.hashed_password
    ):

        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password."
        )

    # Check account status
    if not user.is_active:

        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="User account is inactive."
        )

    # Generate JWT
    access_token = create_access_token(
        user_id=user.user_id
    )

    # Return token
    return TokenResponse(
        access_token=access_token,
        token_type="bearer",
        expires_in=ACCESS_TOKEN_EXPIRE_MINUTES * 60
    )


# =========================================
# ENDPOINT 2: GET CURRENT USER
# =========================================

def get_current_user(
    credentials: Annotated[
        HTTPAuthorizationCredentials | None,
        Depends(bearer_scheme)
    ],
    db: Session = Depends(get_db)
):

    # Check Authorization header
    if credentials is None:

        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authentication required.",
            headers={"WWW-Authenticate": "Bearer"}
        )

    # Check Bearer scheme
    if credentials.scheme.lower() != "bearer":

        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid authentication scheme."
        )

    # Verify JWT
    user_id = decode_access_token(
        credentials.credentials
    )

    if user_id is None:

        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired access token.",
            headers={"WWW-Authenticate": "Bearer"}
        )

    # Retrieve user from PostgreSQL
    user = (
        db.query(User)
        .filter(User.user_id == user_id)
        .first()
    )

    if user is None or not user.is_active:

        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User is unavailable."
        )

    return user


# =========================================
# ENDPOINT 3: USER PROFILE
# =========================================

@router.get(
    "/me",
    response_model=CurrentUserResponse
)
def read_current_user(
    current_user: User = Depends(get_current_user)
):

    return CurrentUserResponse(
        user_id=current_user.user_id,
        username=current_user.username,
        role=current_user.role,
        is_active=current_user.is_active
    )

# =========================================
# ROLE-BASED ACCESS CONTROL
# =========================================

def require_roles(*allowed_roles: str):

    def role_checker(
        current_user: User = Depends(get_current_user)
    ):

        # Check whether user's role is permitted
        if current_user.role not in allowed_roles:

            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You do not have permission to access this resource."
            )

        # Return authenticated user
        return current_user

    return role_checker