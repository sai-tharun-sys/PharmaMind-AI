from pydantic import BaseModel, Field
from pydantic import BaseModel, Field


class RegisterRequest(BaseModel):

    username: str = Field(
        min_length=3,
        max_length=100
    )

    password: str = Field(
        min_length=8,
        max_length=128
    )


class RegisterResponse(BaseModel):

    user_id: int
    username: str
    role: str
    is_active: bool

class LoginRequest(BaseModel):

    username: str = Field(min_length=1)

    password: str = Field(min_length=1)


class TokenResponse(BaseModel):

    access_token: str

    token_type: str = "bearer"

    expires_in: int


class CurrentUserResponse(BaseModel):

    user_id: int

    username: str

    role: str

    is_active: bool