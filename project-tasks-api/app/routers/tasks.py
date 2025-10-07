from fastapi import APIRouter, Depends, Query, status, HTTPException
from typing import Optional
from datetime import date
from app.schemas.task import TaskCreate, TaskUpdate, TaskResponse
from app.services.task import TaskService
from app.database import get_db
from app.core.dependencies import get_current_user
from app.schemas.user import TokenData

router = APIRouter(prefix="/tasks", tags=["tasks"])

@router.post("/projects/{project_id}/tasks", response_model=TaskResponse, status_code=status.HTTP_201_CREATED)
async def create_task(
    project_id: int,
    task_data: TaskCreate,
    db=Depends(get_db),
    current_user: TokenData = Depends(get_current_user)
):
    task_service = TaskService(db)
    try:
        task = await task_service.create_task(project_id, task_data, current_user.user_id)
        return task
    except (ValueError, HTTPException) as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.get("/projects/{project_id}/tasks", response_model=list[TaskResponse])
async def list_project_tasks(
    project_id: int,
    status: Optional[str] = Query(None),
    assignee_id: Optional[int] = Query(None),
    q: Optional[str] = Query(None),
    due_before: Optional[date] = Query(None),
    due_after: Optional[date] = Query(None),
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    db=Depends(get_db),
    current_user: TokenData = Depends(get_current_user)
):
    task_service = TaskService(db)
    tasks = await task_service.list_project_tasks(
        project_id,
        current_user.user_id,
        current_user.role,
        status,
        assignee_id,
        q,
        due_before,
        due_after,
        skip,
        limit
    )
    return tasks

@router.get("/{task_id}", response_model=TaskResponse)
async def get_task(
    task_id: int,
    db=Depends(get_db),
    current_user: TokenData = Depends(get_current_user)
):
    task_service = TaskService(db)
    task = await task_service.get_task(task_id, current_user.user_id, current_user.role)
    return task

@router.patch("/{task_id}", response_model=TaskResponse)
async def update_task(
    task_id: int,
    task_data: TaskUpdate,
    db=Depends(get_db),
    current_user: TokenData = Depends(get_current_user)
):
    task_service = TaskService(db)
    try:
        task = await task_service.update_task(
            task_id, task_data, current_user.user_id, current_user.role
        )
        return task
    except (ValueError, HTTPException) as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.delete("/{task_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_task(
    task_id: int,
    db=Depends(get_db),
    current_user: TokenData = Depends(get_current_user)
):
    task_service = TaskService(db)
    await task_service.delete_task(task_id, current_user.role)
    return None