from sqlalchemy import select
from app.models.audit_log import AuditLog
from app.repositories.base import BaseRepository

class AuditLogRepository(BaseRepository[AuditLog]):
    def __init__(self, db):
        super().__init__(AuditLog, db)
    
    async def get_entity_logs(self, entity: str, entity_id: int, skip: int = 0, limit: int = 100):
        result = await self.db.execute(
            select(AuditLog)
            .where(and_(AuditLog.entity == entity, AuditLog.entity_id == entity_id))
            .order_by(AuditLog.at.desc())
            .offset(skip)
            .limit(limit)
        )
        return result.scalars().all()
    
    async def create_audit_log(
        self, 
        entity: str, 
        entity_id: int, 
        action: str, 
        actor_id: int, 
        payload: dict = None
    ):
        return await self.create(
            entity=entity,
            entity_id=entity_id,
            action=action,
            actor_id=actor_id,
            payload=payload
        )