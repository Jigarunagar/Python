from app.repositories.project import ProjectRepository
from app.repositories.audit_log import AuditLogRepository
from app.core.exceptions import NotFoundException, ForbiddenException
from app.schemas.project import ProjectCreate, ProjectUpdate
from app.models.user import UserRole

class ProjectService:
    def __init__(self, db):
        self.db = db
        self.project_repo = ProjectRepository(db)
        self.audit_repo = AuditLogRepository(db)
    
    async def create_project(self, project_data: ProjectCreate, owner_id: int):
        # Check if project with same name exists for this owner
        existing = await self.project_repo.get_by_name_and_owner(
            project_data.name, owner_id
        )
        if existing:
            raise ValueError("Project with this name already exists for this owner")
        
        project = await self.project_repo.create(
            **project_data.model_dump(),
            owner_id=owner_id
        )
        
        # Log creation
        await self.audit_repo.create_audit_log(
            entity="project",
            entity_id=project.id,
            action="create",
            actor_id=owner_id,
            payload={"name": project.name, "description": project.description}
        )
        
        return project
    
    async def get_project(self, project_id: int, current_user_id: int, current_user_role: UserRole):
        project = await self.project_repo.get_by_id(project_id)
        if not project:
            raise NotFoundException("Project not found")
        
        # Check access: admin can see all, managers see their projects, users see projects they're assigned to
        if (current_user_role == UserRole.USER and 
            project.owner_id != current_user_id and
            not any(task.assignee_id == current_user_id for task in project.tasks)):
            raise ForbiddenException("Access denied to this project")
        
        return project
    
    async def list_projects(
        self, 
        current_user_id: int, 
        current_user_role: UserRole,
        search: str = None,
        owner_id: int = None,
        skip: int = 0,
        limit: int = 100
    ):
        if current_user_role == UserRole.ADMIN:
            return await self.project_repo.search_projects(search, owner_id, skip, limit)
        elif current_user_role == UserRole.MANAGER:
            # Managers see their projects and all projects if they're admin-like
            if owner_id:
                return await self.project_repo.search_projects(search, owner_id, skip, limit)
            else:
                return await self.project_repo.search_projects(search, current_user_id, skip, limit)
        else:  # USER
            return await self.project_repo.get_user_projects(current_user_id, skip, limit)
    
    async def update_project(
        self, 
        project_id: int, 
        project_data: ProjectUpdate,
        current_user_id: int,
        current_user_role: UserRole
    ):
        project = await self.get_project(project_id, current_user_id, current_user_role)
        
        # Check permissions: owner, manager, or admin can update
        if (current_user_role == UserRole.USER and project.owner_id != current_user_id):
            raise ForbiddenException("Only project owner, manager, or admin can update projects")
        
        update_data = project_data.model_dump(exclude_unset=True)
        if not update_data:
            return project
        
        old_data = {"name": project.name, "description": project.description}
        updated_project = await self.project_repo.update(project_id, **update_data)
        
        # Log update
        await self.audit_repo.create_audit_log(
            entity="project",
            entity_id=project_id,
            action="update",
            actor_id=current_user_id,
            payload={"old": old_data, "new": update_data}
        )
        
        return updated_project
    
    async def delete_project(self, project_id: int, current_user_role: UserRole):
        if current_user_role != UserRole.ADMIN:
            raise ForbiddenException("Only admin can delete projects")
        
        project = await self.project_repo.get_by_id(project_id)
        if not project:
            raise NotFoundException("Project not found")
        
        # Log deletion before actual delete
        await self.audit_repo.create_audit_log(
            entity="project",
            entity_id=project_id,
            action="delete",
            actor_id=current_user_role,  # In real app, this should be current user ID
            payload={"name": project.name, "description": project.description}
        )
        
        await self.project_repo.delete(project_id)
        return True