import asyncio
import os
import sys
from sqlalchemy.ext.asyncio import create_async_engine
from app.config import settings

async def wait_for_db():
    engine = create_async_engine(settings.DATABASE_URL)
    for i in range(10):
        try:
            async with engine.connect() as conn:
                print("✅ Database is ready!")
                await engine.dispose()
                return
        except Exception as e:
            print(f"❌ Database not ready, attempt {i+1}/10: {e}")
            await asyncio.sleep(2)
    
    print("❌ Could not connect to database after 10 attempts")
    sys.exit(1)

if __name__ == "__main__":
    asyncio.run(wait_for_db())