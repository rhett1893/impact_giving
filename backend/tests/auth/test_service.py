import pytest
from sqlalchemy import select

from app.auth.security import verify_password
from app.auth.service import (
    register_user, 
    authenticate_user,
    EmailAlreadyRegisteredError,
    InvalidCredentialsError,
)
from app.users.models import User
from app.users.enums import AccountStatus, UserRole

@pytest.mark.asyncio
async def test_register_user_persists_user(db_session):
    user = await register_user(
        db_session,
        email = "new_user_test@example.com", 
        password = "secure_password",\
    )

    assert user.id is not None
    assert user.email == "new_user_test@example.com"
    assert user.role == UserRole.USER
    assert user.status == AccountStatus.ACTIVE

    result = await db_session.execute(
        select(User).where(User.id == user.id)
    )
    saved_user = result.scalar_one()
    assert saved_user.email == "new_user_test@example.com"


@pytest.mark.asyncio
async def test_register_user_hashes_password(db_session):
    password = "secure_password"
    
    user = await register_user(
        db_session,
        email = "password_hash_test@example.com",
        password = password,
    )

    assert user.password_hash != password
    assert verify_password(password, user.password_hash)

@pytest.mark.asyncio
async def test_register_user_rejects_duplicate_email(db_session):
    await register_user(
        db_session, 
        email = "duplicate@example.com",
        password = "secure-password",
    )

    with pytest.raises(EmailAlreadyRegisteredError):
        await register_user(
            db_session, 
            email = "duplicate@example.com",
            password = "whatever-password",
        )

@pytest.mark.asyncio
async def test_authenticated_user_accepts_valid_credentials(db_session):
    created_user = await register_user(
        db_session,
        email = "login-test@example.com",
        password = "correct-password",
    )

    authicated_user = await authenticate_user(
        db_session,
        email = "LOGIN-test@example.com",
        password = "correct-password"

    )

    assert authicated_user.id == created_user.id

@pytest.mark.asyncio
async def test_authenticate_user_rejects_wrong_password(db_session):
    await register_user(
        db_session,
        email = "wrong-password_test@example.com",
        password = "correct-password",
    )

    with pytest.raises(InvalidCredentialsError):
        await authenticate_user(
            db_session,
            email = "wrong-password-test@example.com",
            password = "wrong-password",
        )

@pytest.mark.asyncio
async def test_authenticate_user_rejects_unknown_email(db_session):
    with pytest.raises(InvalidCredentialsError):
        await authenticate_user(
            db_session, 
            email = "does-not-exist@example.com",
            password = "some-password",
        )
