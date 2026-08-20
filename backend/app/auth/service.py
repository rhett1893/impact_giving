from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.users.models import User
from app.auth.security import hash_password, verify_password

class EmailAlreadyRegisteredError(Exception):
    pass

class InvalidCredentialsError(Exception):
    pass

async def register_user(
    session: AsyncSession,
    *,
    email: str, 
    password: str) -> User:

    normalized_email = email.strip().lower()

    result = await session.execute(
        select(User).where(User.email == normalized_email)
    )

    if result.scalar_one_or_none() is not None:
        raise EmailAlreadyRegisteredError


    user = User(
        email=normalized_email, 
        password_hash=hash_password(password),
    )

    session.add(user)
    await session.commit()
    await session.refresh(user)
    return user

async def authenticate_user(
        session: AsyncSession,
        *,
        email: str,
        password: str) -> User:
    normalized_email = email.strip().lower()

    result = await session.execute(
        select(User).where(User.email == normalized_email)
    )

    user = result.scalar_one_or_none()

    if user is None:
        raise InvalidCredentialsError

    if not verify_password(password, user.password_hash):
        raise InvalidCredentialsError

    return user