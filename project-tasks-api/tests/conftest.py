import pytest
import asyncio
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker
from app.database import Base, get_db
from app.main import app
from app.core.security import create_access_token
from app.models.user import UserRole

# Test database
TEST_DATABASE_URL = "postgresql+asyncpg://postgres:password@localhost:5432/test_project_tasks"

engine = create_async_engine(TEST_DATABASE_URL)
TestingSessionLocal = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)

async def override_get_db():
    async with TestingSessionLocal() as session:
        try:
            yield session
            await session.commit()
        except Exception:
            await session.rollback()
            raise
        finally:
            await session.close()

app.dependency_overrides[get_db] = override_get_db

@pytest.fixture(scope="session")
def event_loop():
    loop = asyncio.get_event_loop_policy().new_event_loop()
    yield loop
    loop.close()

@pytest.fixture(scope="function")
async def db_session():
    # Create all tables
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)
        await conn.run_sync(Base.metadata.create_all)
    
    async with TestingSessionLocal() as session:
        yield session
    
    # Clean up
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)

@pytest.fixture
def admin_token():
    return create_access_token(
        data={"sub": "1", "email": "admin@test.com", "role": UserRole.ADMIN}
    )

@pytest.fixture
def manager_token():
    return create_access_token(
        data={"sub": "2", "email": "manager@test.com", "role": UserRole.MANAGER}
    )

@pytest.fixture
def user_token():
    return create_access_token(
        data={"sub": "3", "email": "user@test.com", "role": UserRole.USER}
    )