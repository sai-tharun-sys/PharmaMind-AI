from typing import Literal

from pydantic import BaseModel, Field
from pydantic import BaseModel, Field


class ApprovalDecision(BaseModel):

    decision: str = Field(
        ...,
        pattern="^(APPROVED|REJECTED)$"
    )

    review_comments: str | None = None


class ApprovalRequestCreate(BaseModel):
    document_id: int = Field(gt=0)
    action: str = Field(min_length=3, max_length=100)


class ApprovalRequestResponse(BaseModel):
    approval_id: int
    requested_by: int
    document_id: int
    action: str
    status: str

    class Config:
        from_attributes = True