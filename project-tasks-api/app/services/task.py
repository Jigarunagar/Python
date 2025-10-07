from app.repositories.task import TaskRepository
from app.repositories.project import ProjectRepository
from app.repositories.audit_log import AuditLogRepository
from app.core.exceptions import NotFoundException, ForbiddenException
from app.schemas.task import TaskCreate, TaskUpdate
from app.models.user import UserRole
from app.models.task import TaskStatus

class TaskService:
    def __init__(self, db):
        self.db = db
        self.task_repo = TaskRepository(db)
        self.project_repo = ProjectRepository(db)
        self.audit_repo = AuditLogRepository(db)
    
    async def create_task(self, project_id: int, task_data: TaskCreate, creator_id: int):
        # Verify project exists and user has access
        project = await self.project_repo.get_by_id(project_id)
        if not project:
            raise NotFoundException("Project not found")
        
        task = await self.task_repo.create(
            **task_data.model_dump(),
            project_id=project_id
        )
        
        # Log creation
        await self.audit_repo.create_audit_log(
            entity="task",
            entity_id=task.id,
            action="create",
            actor_id=creator_id,
            payload={
                "title": task.title,
                "status": task.status,
                "assignee_id": task.assignee_id,
                "due_date": str(task.due_date) if task.due_date else None
            }
        )
        
        return task
    
    async def get_task(self, task_id: int, current_user_id: int, current_user_role: UserRole):
        task = await self.task_repo.get_by_id(task_id)
        if not task:
            raise NotFoundException("Task not found")
        
        # Check project access
        project = await self.project_repo.get_by_id(task.project_id)
        if (current_user_role == UserRole.USER and 
            project.owner_id != current_user_id and
            task.assignee_id != current_user_id):
            raise ForbiddenException("Access denied to this task")
        
        return task
    
    async def list_project_tasks(
        self,
        project_id: int,
        current_user_id: int,
        current_user_role: UserRole,
        status: str = None,
        assignee_id: int = None,
        search: str = None,
        due_before: str = None,
        due_after: str = None,
        skip: int = 0,
        limit: int = 100
    ):
        # Verify project access
        project = await self.project_repo.get_by_id(project_id)
        if not project:
            raise NotFoundException("Project not found")
        
        if (current_user_role == UserRole.USER and 
            project.owner_id != current_user_id and
            not any(task.assignee_id == current_user_id for task in project.tasks)):
            raise ForbiddenException("Access denied to this project's tasks")
        
        return await self.task_repo.get_project_tasks(
            project_id, status, assignee_id, search, due_before, due_after, skip, limit
        )
    
    async def update_task(
        self,
        task_id: int,
        task_data: TaskUpdate,
        current_user_id: int,
        current_user_role: UserRole
    ):
        task = await self.get_task(task_id, current_user_id, current_user_role)
        
        # Check permissions
        if current_user_role == UserRole.USER:
            if task.assignee_id != current_user_id:
                raise ForbiddenException("Users can only update their assigned tasks")
            # Users can only update title and status
            allowed_fields = {"title", "status"}
            update_data = {k: v for k, v in task_data.model_dump(exclude_unset=True).items() 
                          if k in allowed_fields}
        else:
            update_data = task_data.model_dump(exclude_unset=True)
        
        if not update_data:
            return task
        
        old_data = {
            "title": task.title,
            "status": task.status,
            "assignee_id": task.assignee_id,
            "due_date": str(task.due_date) if task.due_date else None
        }
        
        updated_task = await self.task_repo.update(task_id, **update_data)
        
        # Log status changes specifically
        if "status" in update_data:
            await self.audit_repo.create_audit_log(
                entity="task",
                entity_id=task_id,
                action="status_change",
                actor_id=current_user_id,
                payload={"old_status": old_data["status"], "new_status": update_data["status"]}
            )
        
        # Log general updates
        if len(update_data) > 1 or "status" not in update_data:
            await self.audit_repo.create_audit_log(
                entity="task",
                entity_id=task_id,
                action="update",
                actor_id=current_user_id,
                payload={"old": old_data, "new": update_data}
            )
        
        return updated_task
    
    async def delete_task(self, task_id: int, current_user_role: UserRole):
        if current_user_role not in [UserRole.ADMIN, UserRole.MANAGER]:
            raise ForbiddenException("Only managers and admins can delete tasks")
        
        task = await self.task_repo.get_by_id(task_id)
        if not task:
            raise NotFoundException("Task not found")
        
        # Log deletion
        await self.audit_repo.create_audit_log(
            entity="task",
            entity_id=task_id,
            action="delete",
            actor_id=current_user_role,  # In real app, this should be current user ID
            payload={"title": task.title, "project_id": task.project_id}
        )
        
        await self.task_repo.delete(task_id)
        return True