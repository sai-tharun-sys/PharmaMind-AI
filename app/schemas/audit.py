from datetime import datetime
from pydantic import BaseModel, ConfigDict


class AuditLogResponse(BaseModel):

    audit_id: int
    user_id: int | None
    document_id: int | None

    action: str
    status: str

    details: str | None
    ip_address: str | None
    created_at: datetime | None

    model_config = ConfigDict(from_attributes=True)