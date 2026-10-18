from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession
from .enums import OrganizationType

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
    search: str | None = Query(default=None, max_length=100),
    city: str | None = Query(default=None, max_length=100),
    state: str | None = Query(default=None, max_length=100),
    organization_type: OrganizationType | None = None,
    tag: str | None = Query(default=None, max_length=100),
    session: AsyncSession = Depends(get_db_session),
) -> list[OrganizationResponse]:
    return await list_approved_organizations(
        session,
        search=search,
        city=city,
        state=state,
        organization_type=organization_type,
        tag=tag,
    )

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