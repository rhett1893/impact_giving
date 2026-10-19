from uuid import uuid4

import pytest
from fastapi import HTTPException
from sqlalchemy import select
from unittest.mock import AsyncMock
from sqlalchemy.exc import IntegrityError

from app.organizations.enums import OrganizationStatus
from app.organizations.models import Tag
from app.organizations.schemas import OrganizationCreate, OrganizationUpdate
from app.organizations.service import (
    approve_organization,
    create_organization,
    reject_organization,
    suspend_organization,
    update_organization,
    get_approved_organization_by_slug,
    list_approved_organizations,
)
from app.users.enums import UserRole
from app.users.models import User


@pytest.mark.asyncio
async def test_create_organization_defaults_to_pending(db_session):
    payload = OrganizationCreate(
        name="Community Food Alliance Service Test",
    )

    organization = await create_organization(
        db_session,
        payload,
    )

    assert organization.name == "Community Food Alliance Service Test"
    assert organization.slug == "community-food-alliance-service-test"
    assert organization.status == OrganizationStatus.PENDING
    assert organization.country == "United States"
    assert organization.tags == []


@pytest.mark.asyncio
async def test_create_organization_with_tags(db_session):
    tag_one = Tag(
        name="Food Security Service Test",
        slug="food-security-service-test",
    )
    tag_two = Tag(
        name="Housing Service Test",
        slug="housing-service-test",
    )

    db_session.add_all([tag_one, tag_two])
    await db_session.commit()

    payload = OrganizationCreate(
        name="Tagged Organization Service Test",
        tag_ids=[tag_one.id, tag_two.id],
    )

    organization = await create_organization(
        db_session,
        payload,
    )

    assert {tag.id for tag in organization.tags} == {
        tag_one.id,
        tag_two.id,
    }


@pytest.mark.asyncio
async def test_create_organization_with_invalid_tag_id(db_session):
    payload = OrganizationCreate(
        name="Invalid Tag Organization Service Test",
        tag_ids=[uuid4()],
    )

    with pytest.raises(HTTPException) as exc_info:
        await create_organization(
            db_session,
            payload,
        )

    assert exc_info.value.status_code == 400
    assert exc_info.value.detail == "One or more tag IDs are invalid."


@pytest.mark.asyncio
async def test_duplicate_names_generate_unique_slugs(db_session):
    first = await create_organization(
        db_session,
        OrganizationCreate(
            name="Duplicate Slug Service Test",
        ),
    )

    second = await create_organization(
        db_session,
        OrganizationCreate(
            name="Duplicate Slug Service Test",
        ),
    )

    assert first.slug == "duplicate-slug-service-test"
    assert second.slug == "duplicate-slug-service-test-2"


@pytest.mark.asyncio
async def test_update_name_regenerates_slug(db_session):
    organization = await create_organization(
        db_session,
        OrganizationCreate(
            name="Original Name Service Test",
        ),
    )

    updated = await update_organization(
        db_session,
        organization,
        OrganizationUpdate(
            name="Updated Name Service Test",
        ),
    )

    assert updated.name == "Updated Name Service Test"
    assert updated.slug == "updated-name-service-test"


@pytest.mark.asyncio
async def test_update_without_name_preserves_slug(db_session):
    organization = await create_organization(
        db_session,
        OrganizationCreate(
            name="Preserve Slug Service Test",
        ),
    )

    original_slug = organization.slug

    updated = await update_organization(
        db_session,
        organization,
        OrganizationUpdate(
            city="Denver",
        ),
    )

    assert updated.city == "Denver"
    assert updated.slug == original_slug


@pytest.mark.asyncio
async def test_approve_organization_sets_approval_metadata(db_session):
    admin = User(
        email="organization-admin-service-test@example.com",
        password_hash="not-a-real-password-hash",
        role=UserRole.ADMIN,
    )

    db_session.add(admin)
    await db_session.commit()

    organization = await create_organization(
        db_session,
        OrganizationCreate(
            name="Approval Service Test",
        ),
    )

    approved = await approve_organization(
        db_session,
        organization,
        admin,
    )

    assert approved.status == OrganizationStatus.APPROVED
    assert approved.approved_at is not None
    assert approved.approved_by_user_id == admin.id


@pytest.mark.asyncio
async def test_reject_organization_clears_approval_metadata(db_session):
    organization = await create_organization(
        db_session,
        OrganizationCreate(
            name="Reject Service Test",
        ),
    )

    rejected = await reject_organization(
        db_session,
        organization,
    )

    assert rejected.status == OrganizationStatus.REJECTED
    assert rejected.approved_at is None
    assert rejected.approved_by_user_id is None

@pytest.mark.asyncio
async def test_cannot_reject_approved_organization(db_session):
    admin = User(
        email="organization-reject-approved-admin@example.com",
        password_hash="not-a-real-password-hash",
        role=UserRole.ADMIN,
    )

    db_session.add(admin)
    await db_session.commit()

    organization = await create_organization(
        db_session,
        OrganizationCreate(
            name="Approved Reject Test",
        ),
    )

    await approve_organization(
        db_session,
        organization,
        admin,
    )

    with pytest.raises(HTTPException) as exc_info:
        await reject_organization(
            db_session,
            organization,
        )

    assert exc_info.value.status_code == 409
    assert exc_info.value.detail == (
        "Cannot transition organization from approved to rejected."
    )
    
@pytest.mark.asyncio
async def test_suspend_organization_preserves_approval_metadata(db_session):
    admin = User(
        email="organization-suspend-admin-service-test@example.com",
        password_hash="not-a-real-password-hash",
        role=UserRole.ADMIN,
    )

    db_session.add(admin)
    await db_session.commit()

    organization = await create_organization(
        db_session,
        OrganizationCreate(
            name="Suspend Service Test",
        ),
    )

    await approve_organization(
        db_session,
        organization,
        admin,
    )

    approved_at = organization.approved_at
    approved_by_user_id = organization.approved_by_user_id

    suspended = await suspend_organization(
        db_session,
        organization,
    )

    assert suspended.status == OrganizationStatus.SUSPENDED
    assert suspended.approved_at == approved_at
    assert suspended.approved_by_user_id == approved_by_user_id


@pytest.mark.asyncio
async def test_list_approved_organizations_excludes_unapproved(db_session):
    admin = User(
        email="public-list-admin-service-test@example.com",
        password_hash="not-a-real-password-hash",
        role=UserRole.ADMIN,
    )
    db_session.add(admin)
    await db_session.commit()

    approved = await create_organization(
        db_session,
        OrganizationCreate(
            name="Public Approved Organization Service Test",
        ),
    )

    pending = await create_organization(
        db_session,
        OrganizationCreate(
            name="Public Pending Organization Service Test",
        ),
    )

    await approve_organization(
        db_session,
        approved,
        admin,
    )

    organizations = await list_approved_organizations(db_session)

    organization_ids = {
        organization.id for organization in organizations
    }

    assert approved.id in organization_ids
    assert pending.id not in organization_ids


@pytest.mark.asyncio
async def test_get_approved_organization_by_slug_hides_pending(
    db_session,
):
    organization = await create_organization(
        db_session,
        OrganizationCreate(
            name="Hidden Pending Organization Service Test",
        ),
    )

    with pytest.raises(HTTPException) as exc_info:
        await get_approved_organization_by_slug(
            db_session,
            organization.slug,
        )

    assert exc_info.value.status_code == 404

@pytest.mark.asyncio
async def test_create_organization_handles_integrity_error(
    db_session,
    monkeypatch,
):
    # Simulate PostgreSQL rejecting a commit.
    async def failing_commit():
        raise IntegrityError(
            statement="INSERT INTO organizations ...",
            params={},
            orig=Exception("duplicate key"),
        )

    rollback_mock = AsyncMock()

    monkeypatch.setattr(db_session, "commit", failing_commit)
    monkeypatch.setattr(db_session, "rollback", rollback_mock)

    with pytest.raises(HTTPException) as exc_info:
        await create_organization(
            db_session,
            OrganizationCreate(
                name="Conflicting Organization",
            ),
        )

    assert exc_info.value.status_code == 409
    assert exc_info.value.detail == (
        "Organization could not be created due to a database conflict."
    )

    rollback_mock.assert_awaited_once()

@pytest.mark.asyncio
async def test_update_organization_handles_integrity_error(
    db_session,
    monkeypatch,
):
    # Create a real organization before simulating the failure.
    organization = await create_organization(
        db_session,
        OrganizationCreate(name="Original Organization"),
    )

    original_name = organization.name

    async def failing_commit():
        raise IntegrityError(
            statement="UPDATE organizations ...",
            params={},
            orig=Exception("duplicate key"),
        )

    rollback_mock = AsyncMock()

    monkeypatch.setattr(db_session, "commit", failing_commit)
    monkeypatch.setattr(db_session, "rollback", rollback_mock)

    with pytest.raises(HTTPException) as exc_info:
        await update_organization(
            db_session,
            organization,
            OrganizationUpdate(name="Conflicting Organization"),
        )

    assert exc_info.value.status_code == 409
    assert exc_info.value.detail == (
        "Organization could not be updated due to a database conflict."
    )

    rollback_mock.assert_awaited_once()