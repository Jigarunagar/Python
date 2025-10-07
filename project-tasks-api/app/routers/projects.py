from fastapi import APIRouter, Depends, Query, status
from typing import Optional
from app.schemas.project import ProjectCreate, ProjectUpdate, ProjectResponse
from app.services.project import ProjectService
from app.database import get_db
from app.core.dependencies import get_current_user, require_manager
from app.schemas.user import TokenData

router = APIRouter(prefix="/projects", tags=["projects"])

@router.post("/", response_model=ProjectResponse, status_code=status.HTTP_201_CREATED)
async def create_project(
    project_data: ProjectCreate,
    db=Depends(get_db),
    current_user: TokenData = Depends(require_manager)
):
    project_service = ProjectService(db)
    try:
        project = await project_service.create_project(project_data, current_user.user_id)
        return project
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.get("/", response_model=list[ProjectResponse])
async def list_projects(
    search: Optional[str] = Query(None),
    owner_id: Optional[int] = Query(None),
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    db=Depends(get_db),
    current_user: TokenData = Depends(get_current_user)
):
    project_service = ProjectService(db)
    projects = await project_service.list_projects(
        current_user.user_id,
        current_user.role,
        search,
        owner_id,
        skip,
        limit
    )
    return projects

@router.get("/{project_id}", response_model=ProjectResponse)
async def get_project(
    project_id: int,
    db=Depends(get_db),
    current_user: TokenData = Depends(get_current_user)
):
    project_service = ProjectService(db)
    project = await project_service.get_project(
        project_id, current_user.user_id, current_user.role
    )
    return project

@router.patch("/{project_id}", response_model=ProjectResponse)
async def update_project(
    project_id: int,
    project_data: ProjectUpdate,
    db=Depends(get_db),
    current_user: TokenData = Depends(get_current_user)
):
    project_service = ProjectService(db)
    try:
        project = await project_service.update_project(
            project_id, project_data, current_user.user_id, current_user.role
        )
        return project
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.delete("/{project_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_project(
    project_id: int,
    db=Depends(get_db),
    current_user: TokenData = Depends(get_current_user)
):
    project_service = ProjectService(db)
    await project_service.delete_project(project_id, current_user.role)
    return None