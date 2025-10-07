from fastapi import APIRouter, Depends, HTTPException, status
from app.schemas.user import UserCreate, Token
from app.services.auth import AuthService
from app.database import get_db
from app.core.dependencies import require_admin, get_current_user
from app.core.exceptions import UnauthorizedException

router = APIRouter(prefix="/auth", tags=["auth"])

@router.post("/signup", status_code=status.HTTP_201_CREATED)
async def signup(
    user_data: UserCreate,
    db=Depends(get_db),
    current_user=Depends(require_admin)
):
    auth_service = AuthService(db)
    try:
        user = await auth_service.create_user(user_data, current_user)
        return {"message": "User created successfully", "user": user}
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.post("/login", response_model=Token)
async def login(
    email: str,
    password: str,
    db=Depends(get_db)
):
    auth_service = AuthService(db)
    try:
        token_data = await auth_service.authenticate_user(email, password)
        return token_data
    except UnauthorizedException as e:
        raise HTTPException(status_code=401, detail=str(e))