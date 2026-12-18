from typing import Literal

from pydantic import BaseModel, Field


# =====================================================
# STEP 1: HUMAN APPROVAL REQUEST
# =====================================================

class AgentApprovalRequest(BaseModel):

    decision: Literal["APPROVED", "REJECTED"]

    comment: str = Field(
        default="",
        max_length=2000
    )


# =====================================================
# STEP 2: HUMAN APPROVAL RESPONSE
# =====================================================

class AgentApprovalResponse(BaseModel):

    thread_id: str

    final_status: str

    reviewer_comment: str

    message: str