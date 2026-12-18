from typing import Optional, Any

from pydantic import BaseModel, Field


# =====================================================
# STEP 1: AGENT CHAT REQUEST
# =====================================================

class AgentChatRequest(BaseModel):

    question: str = Field(
        min_length=3,
        max_length=2000
    )

    document_id: int = Field(
        ge=1
    )

    thread_id: str = Field(
        min_length=1,
        max_length=128
    )


# =====================================================
# STEP 2: AGENT CHAT RESPONSE
# =====================================================

class AgentChatResponse(BaseModel):

    answer: str

    thread_id: str

    messages_in_state: int

    final_status: str

    human_review_required: bool = False

    approval_id: Optional[int] = None

    approval_request: Optional[dict[str, Any]] = None