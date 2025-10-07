from app.repositories.user import UserRepository
from app.core.security import verify_password, create_access_token, get_password_hash
from app.core.exceptions import UnauthorizedException, ForbiddenException
from app.schemas.user import UserCreate, TokenData
from app.models.user import UserRole

class AuthService:
    def __init__(self, db):
        self.db = db
        self.user_repo = UserRepository(db)
    
    async def authenticate_user(self, email: str, password: str) -> dict:
        user = await self.user_repo.get_by_email(email)
        if not user or not verify_password(password, user.password_hash):
            raise UnauthorizedException("Invalid credentials")
        
        access_token = create_access_token(
            data={"sub": str(user.id), "email": user.email, "role": user.role}
        )
        
        return {
            "access_token": access_token,
            "token_type": "bearer",
            "user_id": user.id,
            "email": user.email,
            "role": user.role
        }
    
    async def create_user(self, user_data: UserCreate, current_user: TokenData = None) -> dict:
        # Only admin can create users
        if current_user and current_user.role != UserRole.ADMIN:
            raise ForbiddenException("Only admin can create users")
        
        # Check if user already exists
        existing_user = await self.user_repo.get_by_email(user_data.email)
        if existing_user:
            raise ValueError("User with this email already exists")
        
        # Create user
        user_dict = user_data.model_dump()
        user_dict["password_hash"] = get_password_hash(user_data.password)
        del user_dict["password"]
        
        user = await self.user_repo.create(**user_dict)
        
        return {
            "id": user.id,
            "email": user.email,
            "role": user.role,
            "created_at": user.created_at
        }