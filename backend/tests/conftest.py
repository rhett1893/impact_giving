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
        echo = False,
    )

    TestSessionLocal = async_sessionmaker(
        test_engine, 
        class_= AsyncSession,
        expire_on_commit = False, 
    )

    async with TestSessionLocal() as session:
        yield session
        await session.rollback()

    await test_engine.dispose()

# test_engine = create_async_engine(
#     DATABASE_TEST_URL,
#     echo=False,
# )

# TestSessionLocal = async_sessionmaker(
#     test_engine, 
#     class_=AsyncSession,
#     expire_on_commit=False, 
# )

# @pytest_asyncio.fixture(scope="session", autouse=True)
# async def setup_database():
#     async with test_engine.begin() as connection:
#         await connection.run_sync(Base.metadata.create_all)

#     yield

#     async with test_engine.begin() as connection:
#         await connection.run_sync(Base.metadata.drop_all)

#     await test_engine.dispose()

# @pytest_asyncio.fixture
# async def db_session():
#     async with TestSessionLocal() as session:
#         yield session
#         await session.rollback()

