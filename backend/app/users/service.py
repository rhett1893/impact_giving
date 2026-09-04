from uuid import UUID
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from app.users.models import UserProfile
from app.users.schemas import ProfileUpdateRequest

async def get_user_profile(
    session: AsyncSession,
    *,
    user_id: UUID,
) -> UserProfile | None:
    result = await session.execute(
        select(UserProfile).where(UserProfile.user_id == user_id)
    )
    return result.scalar_one_or_none()

async def update_user_profile(
    session: AsyncSession,
    *,
    user_id: UUID,
    payload: ProfileUpdateRequest,
) -> UserProfile:
    profile = await get_user_profile(
        session,
        user_id=user_id,
    )

    if profile is None:
        profile = UserProfile(
            user_id=user_id,
        )
        session.add(profile)

    update_data = payload.model_dump(
        exclude_unset=True,
    )

    for field, value in update_data.items():
        setattr(profile, field, value)

    await session.commit()
    await session.refresh(profile)

    return profile