from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.auth.dependencies import get_db_session

from .schemas import OrganizationResponse
from .service import (
    get_approved_organization_by_slug,
    list_approved_organizations,
)


router = APIRouter(
    prefix="/organizations",
    tags=["organizations"],
)


@router.get(
    "",
    response_model=list[OrganizationResponse],
)
async def list_organizations(
    session: AsyncSession = Depends(get_db_session),
) -> list[OrganizationResponse]:
    return await list_approved_organizations(session)


@router.get(
    "/{slug}",
    response_model=OrganizationResponse,
)
async def get_organization(
    slug: str,
    session: AsyncSession = Depends(get_db_session),
) -> OrganizationResponse:
    return await get_approved_organization_by_slug(
        session,
        slug,
    )