from sqlalchemy import select, and_, or_
from app.models.project import Project
from app.repositories.base import BaseRepository

class ProjectRepository(BaseRepository[Project]):
    def __init__(self, db):
        super().__init__(Project, db)
    
    async def get_by_name_and_owner(self, name: str, owner_id: int) -> Project | None:
        result = await self.db.execute(
            select(Project).where(
                and_(Project.name == name, Project.owner_id == owner_id)
            )
        )
        return result.scalar_one_or_none()
    
    async def get_user_projects(self, user_id: int, skip: int = 0, limit: int = 100):
        # Users can see projects they own or where they have assigned tasks
        from app.models.task import Task
        
        # Projects owned by user
        owned_projects = select(Project).where(Project.owner_id == user_id)
        
        # Projects where user has assigned tasks
        projects_with_tasks = select(Project).join(Task).where(Task.assignee_id == user_id)
        
        # Combine both
        combined = owned_projects.union(projects_with_tasks).offset(skip).limit(limit)
        
        result = await self.db.execute(combined)
        return result.scalars().all()
    
    async def search_projects(
        self, 
        search: str = None, 
        owner_id: int = None,
        skip: int = 0, 
        limit: int = 100
    ):
        query = select(Project)
        
        if search:
            query = query.where(Project.name.ilike(f"%{search}%"))
        
        if owner_id:
            query = query.where(Project.owner_id == owner_id)
        
        query = query.offset(skip).limit(limit)
        
        result = await self.db.execute(query)
        return result.scalars().all()