from uuid import UUID
from fastapi import HTTPException, status
from sqlalchemy import select, or_, func
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload
from sqlalchemy.exc import IntegrityError
from datetime import datetime, timezone

from .enums import OrganizationStatus, OrganizationType
from .models import Organization, Tag
from .schemas import OrganizationCreate, OrganizationUpdate, TagCreate
from app.users.models import User
import re


def generate_slug(name: str) -> str:
    return "-".join(
        part for part in name.lower().strip().replace("_", " ").split()
    )

async def generate_unique_slug(
    session: AsyncSession,
    name: str,
    exclude_organization_id: UUID | None = None,
) -> str:
    base_slug = generate_slug(name)
    slug = base_slug
    suffix = 2

    while True:
        query = select(Organization.id).where(
            Organization.slug == slug
        )

        if exclude_organization_id is not None:
            query = query.where(
                Organization.id != exclude_organization_id
            )

        result = await session.execute(query)
        if result.scalar_one_or_none() is None:
            return slug
        slug = f"{base_slug}-{suffix}"
        suffix += 1


async def list_tags(
    session: AsyncSession,
) -> list[Tag]:
    result = await session.execute(
        select(Tag).order_by(Tag.name)
    )
    return list(result.scalars().all())

async def create_tag(
    session: AsyncSession,
    payload: TagCreate,
) -> Tag:
    name = payload.name

    slug = re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")

    if not slug:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
            detail="Tag name must contain letters or numbers.",
        )

    result = await session.execute(
        select(Tag).where(
            (Tag.name == name) | (Tag.slug == slug)
        )
    )

    if result.scalar_one_or_none() is not None:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="A tag with this name or slug already exists.",
        )

    tag = Tag(
        name=name,
        slug=slug,
    )

    session.add(tag)

    try:
        await session.commit()
    except IntegrityError:
        await session.rollback()

        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="A tag with this name or slug already exists.",
        )

    await session.refresh(tag)

    return tag


async def get_tags_by_ids(
    session: AsyncSession,
    tag_ids: list[UUID],
) -> list[Tag]:
    if not tag_ids:
        return []

    result = await session.execute(
        select(Tag).where(Tag.id.in_(tag_ids))
    )
    tags = list(result.scalars().all())

    if len(tags) != len(set(tag_ids)):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="One or more tag IDs are invalid.",
        )

    return tags

async def get_organization_by_id(
    session: AsyncSession,
    organization_id: UUID,
) -> Organization:
    result = await session.execute(
        select(Organization)
        .options(selectinload(Organization.tags))
        .where(Organization.id == organization_id)
    )

    organization = result.scalar_one_or_none()

    if organization is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Organization not found.",
        )

    return organization


async def create_organization(
    session: AsyncSession,
    payload: OrganizationCreate,
) -> Organization:
    tags = await get_tags_by_ids(session, payload.tag_ids)

    slug = await generate_unique_slug(
        session,
        payload.name,
    )

    organization = Organization(
        name=payload.name,
        slug=slug,
        description=payload.description,
        mission=payload.mission,
        website_url=payload.website_url,
        logo_url=payload.logo_url,
        city=payload.city,
        state=payload.state,
        country=payload.country,
        organization_type=payload.organization_type,
        tags=tags
    )

    session.add(organization)

    try:
        await session.commit()
    except IntegrityError:
        await session.rollback()

        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Organization could not be created due to a database conflict.",
        ) from None

    await session.refresh(
        organization,
        attribute_names=["tags"],
    )
    return organization

async def update_organization(
    session: AsyncSession,
    organization: Organization,
    payload: OrganizationUpdate,
) -> Organization:
    update_data = payload.model_dump(exclude_unset=True)

    tag_ids = update_data.pop("tag_ids", None)

    # Validate referenced tags before modifying the organization.
    tags = None
    if tag_ids is not None:
        tags = await get_tags_by_ids(session, tag_ids)

    # Generate the slug before applying changes.
    new_slug = None
    if "name" in update_data:
        new_slug = await generate_unique_slug(
            session,
            update_data["name"],
            exclude_organization_id=organization.id,
        )

    for field, value in update_data.items():
        setattr(organization, field, value)

    if new_slug is not None:
        organization.slug = new_slug

    if tags is not None:
        organization.tags = tags

    try:
        await session.commit()
    except IntegrityError:
        await session.rollback()

        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Organization could not be updated due to a database conflict.",
        ) from None

    await session.refresh(
        organization,
        attribute_names=["tags"],
    )
    return organization

async def approve_organization(
    session: AsyncSession,
    organization: Organization,
    admin_user: User,
) -> Organization:
    validate_status_transition(
        organization.status,
        OrganizationStatus.APPROVED,
    )
    organization.status = OrganizationStatus.APPROVED
    organization.approved_at = datetime.now(timezone.utc)
    organization.approved_by_user_id = admin_user.id

    await session.commit()
    await session.refresh(
        organization,
        attribute_names=["tags"],
    )
    return organization

async def reject_organization(
    session: AsyncSession,
    organization: Organization, 
) -> Organization:
    validate_status_transition(
        organization.status,
        OrganizationStatus.REJECTED,
    )
    organization.status = OrganizationStatus.REJECTED
    organization.approved_at = None
    organization.approved_by_user_id = None

    await session.commit()
    await session.refresh(
        organization,
        attribute_names=["tags"],
    )

    return organization

async def suspend_organization(
    session: AsyncSession,
    organization: Organization, 
) ->  Organization:
    validate_status_transition(
        organization.status,
        OrganizationStatus.SUSPENDED,
    )
    organization.status = OrganizationStatus.SUSPENDED

    await session.commit()
    await session.refresh(
        organization,
        attribute_names=["tags"],
    )

    return organization


async def list_approved_organizations(
    session: AsyncSession,
    search: str | None = None,
    city: str | None = None,
    state: str | None = None,
    organization_type: OrganizationType | None = None,
    tag: str | None = None,
) -> list[Organization]:
    query = (
        select(Organization)
        .options(selectinload(Organization.tags))
        .where(
            Organization.status == OrganizationStatus.APPROVED
        )
    )

    # Text search across name, description, and mission
    if search and search.strip():
        search_term = search.strip()

        # Escape SQL LIKE wildcard characters
        escaped_term = (
            search_term
            .replace("\\", "\\\\")
            .replace("%", "\\%")
            .replace("_", "\\_")
        )

        pattern = f"%{escaped_term}%"

        query = query.where(
            or_(
                Organization.name.ilike(pattern, escape="\\"),
                Organization.description.ilike(pattern, escape="\\"),
                Organization.mission.ilike(pattern, escape="\\"),
            )
        )

    # Case-insensitive exact city match
    if city and city.strip():
        query = query.where(
            func.lower(Organization.city) == city.strip().lower()
        )

    # Case-insensitive exact state match
    if state and state.strip():
        query = query.where(
            func.lower(Organization.state) == state.strip().lower()
        )

    # Organization type filter
    if organization_type is not None:
        query = query.where(
            Organization.organization_type == organization_type
        )

    # Tag filter using the existing many-to-many relationship
    if tag and tag.strip():
        query = query.where(
            Organization.tags.any(
                Tag.slug == tag.strip().lower()
            )
        )

    query = query.order_by(Organization.name)

    result = await session.execute(query)

    return list(result.scalars().all())


async def get_approved_organization_by_slug(
    session: AsyncSession,
    slug: str,
) -> Organization:
    result = await session.execute(
        select(Organization)
        .options(selectinload(Organization.tags))
        .where(
            Organization.slug == slug,
            Organization.status == OrganizationStatus.APPROVED,
        )
    )

    organization = result.scalar_one_or_none()

    if organization is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Organization not found.",
        )

    return organization

async def list_all_organizations(
    session: AsyncSession,
) -> list[Organization]:
    result = await session.execute(
        select(Organization)
        .options(selectinload(Organization.tags))
        .order_by(Organization.name)
    )

    return list(result.scalars().all())

def validate_status_transition(
    current_status: OrganizationStatus,
    target_status: OrganizationStatus,
) -> None:
    allowed_transitions = {
        OrganizationStatus.PENDING: {
            OrganizationStatus.APPROVED,
            OrganizationStatus.REJECTED,
        },
        OrganizationStatus.APPROVED: {
            OrganizationStatus.SUSPENDED,
        },
        OrganizationStatus.SUSPENDED: {
            OrganizationStatus.APPROVED,
        },
        OrganizationStatus.REJECTED: set(),
    }

    if target_status not in allowed_transitions[current_status]:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=(
                f"Cannot transition organization from "
                f"{current_status.value} to {target_status.value}."
            ),
        )