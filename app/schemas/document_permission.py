from typing import Literal
from datetime import datetime
from pydantic import BaseModel, Field


class DocumentPermissionCreate(BaseModel):

    user_id: int = Field(gt=0)

    access_level: Literal[
        "read",
        "write",
        "admin"
    ]


class DocumentPermissionResponse(BaseModel):

    permission_id: int

    document_id: int

    user_id: int

    access_level: str

    created_at: str
    created_at: datetime
