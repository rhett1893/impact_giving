import os 

import pytest_asyncio
from sqlalchemy.ext.asyncio import (
    AsyncSession, 
    async_sessionmaker, 
    create_async_engine
)

from app.database import Base

DATABASE_TEST_URL = os.environ["DATABASE_TEST_URL"]

@pytest_asyncio.fixture(scope = "session", autouse = True)
async def setup_database():
    test_engine = create_async_engine(
        DATABASE_TEST_URL,
        echo = False,
    )

    async with test_engine.begin() as connection:
        await connection.run_sync(Base.metadata.create_all)

    yield

    async with test_engine.begin() as connection:
        await connection.run_sync(Base.metadata.drop_all)

    await test_engine.dispose()

@pytest_asyncio.fixture
async def db_session():
    test_engine = create_async_engine(
        DATABASE_TEST_URL,
        echo=False,
    )

    async with test_engine.connect() as connection:
        transaction = await connection.begin()

        TestSessionLocal = async_sessionmaker(
            bind=connection,
            class_=AsyncSession,
            expire_on_commit=False,
            join_transaction_mode="create_savepoint",
        )

        try:
            async with TestSessionLocal() as session:
                yield session
        finally:
            await transaction.rollback()

    await test_engine.dispose()