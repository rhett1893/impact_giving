from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.auth.dependencies import get_current_user, get_db_session
from app.users.models import User
from app.users.schemas import ProfileResponse, ProfileUpdateRequest
from app.users.service import get_user_profile, update_user_profile

router = APIRouter(
    prefix="/profile",
    tags=["profile"],
)

@router.get(
    "",
    response_model=ProfileResponse,
)
async def read_profile(
    user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_db_session),
):
    profile = await get_user_profile(
        session,
        user_id=user.id,
    )
    if profile is None:
       return ProfileResponse(
         user_id=user.id,
         first_name=None,
         last_name=None,
         display_name=None,
         bio=None,
         location=None,
       )

    return profile

@router.patch(
    "",
    response_model=ProfileResponse,
)
async def patch_profile( 
    payload: ProfileUpdateRequest,
    user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_db_session),
):
    return await update_user_profile(
        session,
        user_id=user.id,
        payload=payload,
    )