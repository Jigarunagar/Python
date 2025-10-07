from pydantic import BaseModel
from datetime import datetime
from typing import Optional, Any

class AuditLogBase(BaseModel):
    entity: str
    entity_id: int
    action: str
    payload: Optional[dict[str, Any]] = None

class AuditLogResponse(AuditLogBase):
    id: int
    actor_id: int
    at: datetime
    actor_email: str
    
    class Config:
        from_attributes = True