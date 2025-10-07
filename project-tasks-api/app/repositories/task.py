from sqlalchemy import select, and_, or_
from datetime import date
from app.models.task import Task
from app.repositories.base import BaseRepository

class TaskRepository(BaseRepository[Task]):
    def __init__(self, db):
        super().__init__(Task, db)
    
    async def get_project_tasks(
        self,
        project_id: int,
        status: str = None,
        assignee_id: int = None,
        search: str = None,
        due_before: date = None,
        due_after: date = None,
        skip: int = 0,
        limit: int = 100
    ):
        query = select(Task).where(Task.project_id == project_id)
        
        if status:
            query = query.where(Task.status == status)
        
        if assignee_id:
            query = query.where(Task.assignee_id == assignee_id)
        
        if search:
            query = query.where(Task.title.ilike(f"%{search}%"))
        
        if due_before:
            query = query.where(Task.due_date <= due_before)
        
        if due_after:
            query = query.where(Task.due_date >= due_after)
        
        query = query.offset(skip).limit(limit)
        
        result = await self.db.execute(query)
        return result.scalars().all()
    
    async def get_user_assigned_tasks(self, user_id: int, skip: int = 0, limit: int = 100):
        result = await self.db.execute(
            select(Task)
            .where(Task.assignee_id == user_id)
            .offset(skip)
            .limit(limit)
        )
        return result.scalars().all()