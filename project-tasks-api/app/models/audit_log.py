from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, JSON, Text
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from app.database import Base

class AuditLog(Base):
    __tablename__ = "audit_logs"
    
    id = Column(Integer, primary_key=True, index=True)
    entity = Column(String, nullable=False)  # "project" or "task"
    entity_id = Column(Integer, nullable=False)
    action = Column(String, nullable=False)  # "create", "update", "delete"
    actor_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    at = Column(DateTime(timezone=True), server_default=func.now())
    payload = Column(JSON, nullable=True)
    
    actor = relationship("User")
    
    def __repr__(self):
        return f"<AuditLog(id={self.id}, entity={self.entity}, action={self.action})>"