from datetime import datetime

from pydantic import BaseModel, ConfigDict


class DocumentCreate(BaseModel):

    document_name: str
    document_type: str | None = None
    research_project: str | None = None


class DocumentResponse(BaseModel):

    model_config = ConfigDict(from_attributes=True)

    document_id: int
    document_name: str
    document_type: str | None
    research_project: str | None
    processing_status: str
    created_at: datetime