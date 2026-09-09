import pytest
from httpx import ASGITransport, AsyncClient

from app.auth.dependencies import get_db_session
from app.main import app
from app.organizations.models import Tag
from app.organizations.schemas import OrganizationCreate
from app.organizations.service import (
    approve_organization,
    create_organization,
)
from app.users.enums import UserRole
from app.users.models import User


@pytest.mark.asyncio
async def test_list_organizations_returns_only_approved(db_session):
    async def override_get_db_session():
        yield db_session

    app.dependency_overrides[get_db_session] = override_get_db_session

    try:
        admin = User(
            email="organization-router-list-admin@example.com",
            password_hash="not-a-real-password-hash",
            role=UserRole.ADMIN,
        )
        db_session.add(admin)
        await db_session.commit()

        approved = await create_organization(
            db_session,
            OrganizationCreate(
                name="Approved Public Router Test",
            ),
        )

        pending = await create_organization(
            db_session,
            OrganizationCreate(
                name="Pending Public Router Test",
            ),
        )

        await approve_organization(
            db_session,
            approved,
            admin,
        )

        transport = ASGITransport(app=app)

        async with AsyncClient(
            transport=transport,
            base_url="http://test",
        ) as client:
            response = await client.get("/organizations")

    finally:
        app.dependency_overrides.clear()

    assert response.status_code == 200

    body = response.json()

    organization_ids = {
        organization["id"]
        for organization in body
    }

    assert str(approved.id) in organization_ids
    assert str(pending.id) not in organization_ids


@pytest.mark.asyncio
async def test_get_approved_organization_by_slug(db_session):
    async def override_get_db_session():
        yield db_session

    app.dependency_overrides[get_db_session] = override_get_db_session

    try:
        admin = User(
            email="organization-router-detail-admin@example.com",
            password_hash="not-a-real-password-hash",
            role=UserRole.ADMIN,
        )
        db_session.add(admin)
        await db_session.commit()

        tag = Tag(
            name="Medical Debt Router Test",
            slug="medical-debt-router-test",
        )
        db_session.add(tag)
        await db_session.commit()

        organization = await create_organization(
            db_session,
            OrganizationCreate(
                name="Approved Detail Router Test",
                city="Denver",
                state="Colorado",
                tag_ids=[tag.id],
            ),
        )

        await approve_organization(
            db_session,
            organization,
            admin,
        )

        transport = ASGITransport(app=app)

        async with AsyncClient(
            transport=transport,
            base_url="http://test",
        ) as client:
            response = await client.get(
                f"/organizations/{organization.slug}"
            )

    finally:
        app.dependency_overrides.clear()

    assert response.status_code == 200

    body = response.json()

    assert body["id"] == str(organization.id)
    assert body["name"] == "Approved Detail Router Test"
    assert body["slug"] == organization.slug
    assert body["city"] == "Denver"
    assert body["state"] == "Colorado"
    assert body["status"] == "approved"

    assert len(body["tags"]) == 1
    assert body["tags"][0]["name"] == "Medical Debt Router Test"
    assert body["tags"][0]["slug"] == "medical-debt-router-test"


@pytest.mark.asyncio
async def test_get_pending_organization_by_slug_returns_404(db_session):
    async def override_get_db_session():
        yield db_session

    app.dependency_overrides[get_db_session] = override_get_db_session

    try:
        organization = await create_organization(
            db_session,
            OrganizationCreate(
                name="Hidden Pending Router Test",
            ),
        )

        transport = ASGITransport(app=app)

        async with AsyncClient(
            transport=transport,
            base_url="http://test",
        ) as client:
            response = await client.get(
                f"/organizations/{organization.slug}"
            )

    finally:
        app.dependency_overrides.clear()

    assert response.status_code == 404
    assert response.json() == {
        "detail": "Organization not found."
    }
    