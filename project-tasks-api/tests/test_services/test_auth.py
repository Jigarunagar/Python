import pytest
from app.services.auth import AuthService
from app.schemas.user import UserCreate
from app.models.user import UserRole

@pytest.mark.asyncio
async def test_authenticate_user_success(db_session):
    auth_service = AuthService(db_session)
    
    # First create a user
    user_data = UserCreate(
        email="test@example.com",
        password="test123",
        role=UserRole.USER
    )
    await auth_service.create_user(user_data)
    
    # Test authentication
    result = await auth_service.authenticate_user("test@example.com", "test123")
    assert "access_token" in result
    assert result["email"] == "test@example.com"

@pytest.mark.asyncio
async def test_authenticate_user_invalid_credentials(db_session):
    auth_service = AuthService(db_session)
    
    with pytest.raises(Exception):
        await auth_service.authenticate_user("nonexistent@example.com", "wrongpass")

@pytest.mark.asyncio
async def test_create_user_success(db_session):
    auth_service = AuthService(db_session)
    
    user_data = UserCreate(
        email="newuser@example.com",
        password="newpass123",
        role=UserRole.USER
    )
    
    user = await auth_service.create_user(user_data)
    assert user["email"] == "newuser@example.com"
    assert user["role"] == UserRole.USER

@pytest.mark.asyncio
async def test_create_user_duplicate_email(db_session):
    auth_service = AuthService(db_session)
    
    user_data = UserCreate(
        email="duplicate@example.com",
        password="test123",
        role=UserRole.USER
    )
    
    await auth_service.create_user(user_data)
    
    with pytest.raises(ValueError, match="already exists"):
        await auth_service.create_user(user_data)