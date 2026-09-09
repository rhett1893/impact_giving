from uuid import UUID
from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from app.auth.dependencies import get_db_session, require_admin
from app.users.models import User
from .schemas import OrganizationCreate, OrganizationResponse, OrganizationUpdate
from .service import (
    approve_organization,
    create_organization,
    get_organization_by_id,
    list_all_organizations,
    reject_organization,
    suspend_organization,
    update_organization,
)


router = APIRouter(
    prefix="/admin/organizations",
    tags=["admin-organizations"],
    dependencies=[Depends(require_admin)],
)


@router.get(
    "",
    response_model=list[OrganizationResponse],
)
async def list_organizations(
    session: AsyncSession = Depends(get_db_session),
) -> list[OrganizationResponse]:
    return await list_all_organizations(session)


@router.post(
    "",
    response_model=OrganizationResponse,
    status_code=201,
)
async def create_new_organization(
    payload: OrganizationCreate,
    session: AsyncSession = Depends(get_db_session),
) -> OrganizationResponse:
    return await create_organization(
        session,
        payload,
    )


@router.get(
    "/{organization_id}",
    response_model=OrganizationResponse,
)
async def get_organization(
    organization_id: UUID,
    session: AsyncSession = Depends(get_db_session),
) -> OrganizationResponse:
    return await get_organization_by_id(
        session,
        organization_id,
    )


@router.patch(
    "/{organization_id}",
    response_model=OrganizationResponse,
)
async def update_existing_organization(
    organization_id: UUID,
    payload: OrganizationUpdate,
    session: AsyncSession = Depends(get_db_session),
) -> OrganizationResponse:
    organization = await get_organization_by_id(
        session,
        organization_id,
    )

    return await update_organization(
        session,
        organization,
        payload,
    )

@router.post(
    "/{organization_id}/approve",
    response_model=OrganizationResponse,
)
async def approve_existing_organization(
    organization_id: UUID,
    session: AsyncSession = Depends(get_db_session),
    admin_user: User = Depends(require_admin),
) -> OrganizationResponse:
    organization = await get_organization_by_id(
        session,
        organization_id,
    )

    return await approve_organization(
        session,
        organization,
        admin_user,
    )


@router.post(
    "/{organization_id}/reject",
    response_model=OrganizationResponse,
)
async def reject_existing_organization(
    organization_id: UUID,
    session: AsyncSession = Depends(get_db_session),
) -> OrganizationResponse:
    organization = await get_organization_by_id(
        session,
        organization_id,
    )

    return await reject_organization(
        session,
        organization,
    )


@router.post(
    "/{organization_id}/suspend",
    response_model=OrganizationResponse,
)
async def suspend_existing_organization(
    organization_id: UUID,
    session: AsyncSession = Depends(get_db_session),
) -> OrganizationResponse:
    organization = await get_organization_by_id(
        session,
        organization_id,
    )

    return await suspend_organization(
        session,
        organization,
    )