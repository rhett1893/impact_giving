from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.auth.dependencies import get_db_session, require_admin

from .schemas import TagCreate, TagResponse
from .service import create_tag

router = APIRouter(
    prefix="/admin/tags",
    tags=["admin-tags"],
    dependencies=[Depends(require_admin)],
)

@router.post(
    "",
    response_model=TagResponse,
    status_code=201,
)
async def create_new_tag(
    payload: TagCreate,
    session: AsyncSession = Depends(get_db_session),
) -> TagResponse:
    return await create_tag(session, payload)