import asyncio
import os
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker
from app.config import settings
from app.models.user import User, UserRole
from app.models.project import Project
from app.models.task import Task, TaskStatus
from app.core.security import get_password_hash
from datetime import datetime, timedelta
import random

async def seed_database():
    engine = create_async_engine(settings.DATABASE_URL)
    AsyncSessionLocal = sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)
    
    async with AsyncSessionLocal() as session:
        # Create admin user
        admin = User(
            email="admin@example.com",
            password_hash=get_password_hash("admin123"),
            role=UserRole.ADMIN
        )
        session.add(admin)
        await session.flush()
        
        # Create managers
        managers = []
        for i in range(2):
            manager = User(
                email=f"manager{i+1}@example.com",
                password_hash=get_password_hash(f"manager{i+1}123"),
                role=UserRole.MANAGER
            )
            managers.append(manager)
            session.add(manager)
        
        await session.flush()
        
        # Create regular users
        users = []
        for i in range(3):
            user = User(
                email=f"user{i+1}@example.com",
                password_hash=get_password_hash(f"user{i+1}123"),
                role=UserRole.USER
            )
            users.append(user)
            session.add(user)
        
        await session.flush()
        
        # Create projects
        projects = []
        project_names = ["Website Redesign", "Mobile App", "API Development"]
        
        for i, name in enumerate(project_names):
            project = Project(
                name=name,
                description=f"Description for {name} project",
                owner_id=managers[i % len(managers)].id
            )
            projects.append(project)
            session.add(project)
        
        await session.flush()
        
        # Create tasks
        task_titles = [
            "Design homepage", "Implement auth", "Write tests", "Deploy to production",
            "Create wireframes", "Setup CI/CD", "Document API", "Performance testing",
            "User research", "Bug fixes", "Code review", "Security audit"
        ]
        
        statuses = [TaskStatus.TODO, TaskStatus.DOING, TaskStatus.DONE]
        
        for i, title in enumerate(task_titles):
            task = Task(
                project_id=projects[i % len(projects)].id,
                title=title,
                status=random.choice(statuses),
                assignee_id=random.choice(users).id if random.random() > 0.3 else None,
                due_date=datetime.now() + timedelta(days=random.randint(1, 30))
            )
            session.add(task)
        
        await session.commit()
        print("✅ Database seeded successfully!")
    
    await engine.dispose()

if __name__ == "__main__":
    asyncio.run(seed_database())