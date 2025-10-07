from pydantic import BaseModel
from datetime import datetime, date
from typing import Optional
from app.models.task import TaskStatus

class TaskBase(BaseModel):
    title: str
    status: TaskStatus = TaskStatus.TODO
    assignee_id: Optional[int] = None
    due_date: Optional[date] = None

class TaskCreate(TaskBase):
    pass

class TaskUpdate(BaseModel):
    title: Optional[str] = None
    status: Optional[TaskStatus] = None
    assignee_id: Optional[int] = None
    due_date: Optional[date] = None

class TaskResponse(TaskBase):
    id: int
    project_id: int
    created_at: datetime
    updated_at: Optional[datetime] = None
    
    class Config:
        from_attributes = True

class TaskWithDetails(TaskResponse):
    project_name: str
    assignee_email: Optional[str] = None