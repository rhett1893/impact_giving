import pytest
from httpx import ASGITransport, AsyncClient

from app.auth.dependencies import get_db_session
from app.auth.service import register_user
from app.main import app
from app.users.enums import UserRole
from app.users.models import User
from app.organizations.schemas import OrganizationCreate
from app.organizations.service import create_organization

@pytest.mark.asyncio
async def test_admin_organizations_rejects_unauthenticated_user(db_session):
    async def override_get_db_session():
        yield db_session

    app.dependency_overrides[get_db_session] = override_get_db_session

    try:
        transport = ASGITransport(app=app)

        async with AsyncClient(
            transport=transport,
            base_url="http://test",
        ) as client:
            response = await client.get("/admin/organizations")

    finally:
        app.dependency_overrides.clear()

    assert response.status_code == 401
    assert response.json() == {
        "detail": "Authentication required."
    }


@pytest.mark.asyncio
async def test_admin_organizations_rejects_regular_user(db_session):
    async def override_get_db_session():
        yield db_session

    app.dependency_overrides[get_db_session] = override_get_db_session

    try:
        await register_user(
            db_session,
            email="regular-org-admin-test@example.com",
            password="secure-password",
        )

        transport = ASGITransport(app=app)

        async with AsyncClient(
            transport=transport,
            base_url="http://test",
        ) as client:
            login_response = await client.post(
                "/auth/login",
                json={
                    "email": "regular-org-admin-test@example.com",
                    "password": "secure-password",
                },
            )

            assert login_response.status_code == 200

            response = await client.get("/admin/organizations")

    finally:
        app.dependency_overrides.clear()

    assert response.status_code == 403
    assert response.json() == {
        "detail": "Administrator access required."
    }


@pytest.mark.asyncio
async def test_admin_organizations_allows_admin(db_session):
    async def override_get_db_session():
        yield db_session

    app.dependency_overrides[get_db_session] = override_get_db_session

    try:
        # admin = User(
        #     email="allowed-org-admin-test@example.com",
        #     password_hash="temporary",
        #     role=UserRole.ADMIN,
        # )
        # db_session.add(admin)
        # await db_session.commit()

        registered_user = await register_user(
            db_session,
            email="admin-login-org-test@example.com",
            password="secure-password",
        )
        registered_user.role = UserRole.ADMIN
        await db_session.commit()

        transport = ASGITransport(app=app)

        async with AsyncClient(
            transport=transport,
            base_url="http://test",
        ) as client:
            login_response = await client.post(
                "/auth/login",
                json={
                    "email": "admin-login-org-test@example.com",
                    "password": "secure-password",
                },
            )

            assert login_response.status_code == 200

            response = await client.get("/admin/organizations")

    finally:
        app.dependency_overrides.clear()

    assert response.status_code == 200
    assert isinstance(response.json(), list)

@pytest.mark.asyncio
async def test_approve_organization_makes_it_public(db_session):
    async def override_get_db_session():
        yield db_session

    app.dependency_overrides[get_db_session] = override_get_db_session

    try:
        admin = await register_user(
            db_session,
            email="approve-router-admin@example.com",
            password="secure-password",
        )
        admin.role = UserRole.ADMIN
        await db_session.commit()

        organization = await create_organization(
            db_session,
            OrganizationCreate(
                name="Approval Visibility Router Test",
            ),
        )

        transport = ASGITransport(app=app)

        async with AsyncClient(
            transport=transport,
            base_url="http://test",
        ) as client:
            # Before approval, the public endpoint hides it.
            before_response = await client.get(
                f"/organizations/{organization.slug}"
            )

            assert before_response.status_code == 404

            login_response = await client.post(
                "/auth/login",
                json={
                    "email": "approve-router-admin@example.com",
                    "password": "secure-password",
                },
            )

            assert login_response.status_code == 200

            approve_response = await client.post(
                f"/admin/organizations/{organization.id}/approve"
            )

            assert approve_response.status_code == 200
            assert approve_response.json()["status"] == "approved"
            assert approve_response.json()["approved_at"] is not None
            assert (
                approve_response.json()["approved_by_user_id"]
                == str(admin.id)
            )

            # Approval should now expose the organization publicly.
            after_response = await client.get(
                f"/organizations/{organization.slug}"
            )

    finally:
        app.dependency_overrides.clear()

    assert after_response.status_code == 200
    assert after_response.json()["id"] == str(organization.id)


@pytest.mark.asyncio
async def test_suspend_organization_removes_it_from_public_api(db_session):
    async def override_get_db_session():
        yield db_session

    app.dependency_overrides[get_db_session] = override_get_db_session

    try:
        admin = await register_user(
            db_session,
            email="suspend-router-admin@example.com",
            password="secure-password",
        )
        admin.role = UserRole.ADMIN
        await db_session.commit()

        organization = await create_organization(
            db_session,
            OrganizationCreate(
                name="Suspension Visibility Router Test",
            ),
        )

        transport = ASGITransport(app=app)

        async with AsyncClient(
            transport=transport,
            base_url="http://test",
        ) as client:
            login_response = await client.post(
                "/auth/login",
                json={
                    "email": "suspend-router-admin@example.com",
                    "password": "secure-password",
                },
            )

            assert login_response.status_code == 200

            approve_response = await client.post(
                f"/admin/organizations/{organization.id}/approve"
            )
            assert approve_response.status_code == 200

            public_response = await client.get(
                f"/organizations/{organization.slug}"
            )
            assert public_response.status_code == 200

            suspend_response = await client.post(
                f"/admin/organizations/{organization.id}/suspend"
            )

            assert suspend_response.status_code == 200
            assert suspend_response.json()["status"] == "suspended"

            hidden_response = await client.get(
                f"/organizations/{organization.slug}"
            )

    finally:
        app.dependency_overrides.clear()

    assert hidden_response.status_code == 404