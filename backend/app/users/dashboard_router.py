from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.auth.dependencies import get_current_user, get_db_session
from app.users.dashboard_schemas import DashboardResponse
from app.users.dashboard_service import get_dashboard
from app.users.models import User

router = APIRouter(
    prefix="/dashboard",
    tags=["dashboard"],
)

@router.get("", response_model=DashboardResponse)
async def read_dashboard(
    user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_db_session),
):
    return await get_dashboard(
        session,
        user_id=user.id,
        email=user.email,
    )