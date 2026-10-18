from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.auth.dependencies import get_db_session

from .schemas import TagResponse
from .service import list_tags


router = APIRouter(
    prefix="/tags",
    tags=["tags"],
)


@router.get(
    "",
    response_model=list[TagResponse],
)
async def get_tags(
    session: AsyncSession = Depends(get_db_session),
) -> list[TagResponse]:
    return await list_tags(session)