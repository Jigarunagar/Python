from sqlalchemy import select
from app.models.user import User
from app.repositories.base import BaseRepository

class UserRepository(BaseRepository[User]):
    def __init__(self, db):
        super().__init__(User, db)
    
    async def get_by_email(self, email: str) -> User | None:
        result = await self.db.execute(select(User).where(User.email == email))
        return result.scalar_one_or_none()
    
    async def get_users_by_role(self, role: str, skip: int = 0, limit: int = 100):
        result = await self.db.execute(
            select(User).where(User.role == role).offset(skip).limit(limit)
        )
        return result.scalars().all()