from uuid import UUID
from sqlalchemy.ext.asyncio import AsyncSession

# from app.users.schemas import ProfileResponse
from app.users.service import get_user_profile
from app.users.dashboard_schemas import DashboardResponse

async def get_dashboard(
    session: AsyncSession,
    *,
    user_id: UUID,
    email: str,
) -> DashboardResponse:
    profile = await get_user_profile(
        session,
        user_id=user_id,
    )

    display_name = None

    if profile is not None:
        display_name = profile.display_name

    return DashboardResponse(
        email=email,
        display_name=display_name,
        donation_total=0.0,
        impact_score=0,
        recent_activity=[],
        upcoming_events=[],
        favorite_charities=[],
    )
    