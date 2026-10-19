import pytest
from httpx import ASGITransport, AsyncClient
from uuid import uuid4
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

@pytest.mark.asyncio
async def test_invalid_tag_update_preserves_organization(db_session):
    async def override_get_db_session():
        yield db_session

    app.dependency_overrides[get_db_session] = override_get_db_session

    try:
        # Create an administrator.
        admin = await register_user(
            db_session,
            email="invalid-tag-update-admin@example.com",
            password="secure-password",
        )
        admin.role = UserRole.ADMIN
        await db_session.commit()

        # Create an organization with known initial values.
        organization = await create_organization(
            db_session,
            OrganizationCreate(
                name="Original Organization Name",
                mission="Original mission",
            ),
        )

        organization_id = organization.id
        original_slug = organization.slug

        transport = ASGITransport(app=app)

        async with AsyncClient(
            transport=transport,
            base_url="http://test",
        ) as client:
            login_response = await client.post(
                "/auth/login",
                json={
                    "email": "invalid-tag-update-admin@example.com",
                    "password": "secure-password",
                },
            )

            assert login_response.status_code == 200

            # Attempt to update multiple fields while referencing
            # a tag that does not exist.
            update_response = await client.patch(
                f"/admin/organizations/{organization_id}",
                json={
                    "name": "Changed Organization Name",
                    "mission": "Changed mission",
                    "tag_ids": [str(uuid4())],
                },
            )

            assert update_response.status_code == 400
            assert update_response.json()["detail"] == (
                "One or more tag IDs are invalid."
            )

            # Fetch the organization again to verify that
            # the failed request did not modify anything.
            get_response = await client.get(
                f"/admin/organizations/{organization_id}"
            )

            assert get_response.status_code == 200

            saved_organization = get_response.json()

            assert saved_organization["name"] == (
                "Original Organization Name"
            )
            assert saved_organization["slug"] == original_slug
            assert saved_organization["mission"] == "Original mission"
            assert saved_organization["tags"] == []

    finally:
        app.dependency_overrides.clear()

@pytest.mark.asyncio
async def test_admin_can_create_organization(db_session):
    async def override_get_db_session():
        yield db_session

    app.dependency_overrides[get_db_session] = override_get_db_session

    try:
        admin = await register_user(
            db_session,
            email="create-org-admin@example.com",
            password="secure-password",
        )
        admin.role = UserRole.ADMIN
        await db_session.commit()

        transport = ASGITransport(app=app)

        async with AsyncClient(
            transport=transport,
            base_url="http://test",
        ) as client:
            login_response = await client.post(
                "/auth/login",
                json={
                    "email": "create-org-admin@example.com",
                    "password": "secure-password",
                },
            )

            assert login_response.status_code == 200

            create_response = await client.post(
                "/admin/organizations",
                json={
                    "name": "  Denver   Community Initiative  ",
                    "mission": "Support Denver communities",
                    "city": "  Denver  ",
                    "state": "Colorado",
                    "organization_type": "nonprofit",
                },
            )

            assert create_response.status_code == 201

            created = create_response.json()

            assert created["name"] == "Denver Community Initiative"
            assert created["slug"] == "denver-community-initiative"
            assert created["status"] == "pending"
            assert created["city"] == "Denver"
            assert created["state"] == "Colorado"
            assert created["mission"] == "Support Denver communities"
            assert created["tags"] == []

            # Verify the new organization can be retrieved.
            get_response = await client.get(
                f"/admin/organizations/{created['id']}"
            )

            assert get_response.status_code == 200
            assert get_response.json()["id"] == created["id"]

    finally:
        app.dependency_overrides.clear()

@pytest.mark.asyncio
async def test_admin_can_update_organization(db_session):
    async def override_get_db_session():
        yield db_session

    app.dependency_overrides[get_db_session] = override_get_db_session

    try:
        admin = await register_user(
            db_session,
            email="update-org-admin@example.com",
            password="secure-password",
        )
        admin.role = UserRole.ADMIN
        await db_session.commit()

        organization = await create_organization(
            db_session,
            OrganizationCreate(
                name="Original Community Organization",
                mission="Original mission",
                city="Denver",
                state="Colorado",
            ),
        )

        organization_id = organization.id

        transport = ASGITransport(app=app)

        async with AsyncClient(
            transport=transport,
            base_url="http://test",
        ) as client:
            login_response = await client.post(
                "/auth/login",
                json={
                    "email": "update-org-admin@example.com",
                    "password": "secure-password",
                },
            )

            assert login_response.status_code == 200

            update_response = await client.patch(
                f"/admin/organizations/{organization_id}",
                json={
                    "name": "  Updated   Community Organization  ",
                    "mission": "Updated mission",
                },
            )

            assert update_response.status_code == 200

            updated = update_response.json()

            assert updated["name"] == "Updated Community Organization"
            assert updated["slug"] == "updated-community-organization"
            assert updated["mission"] == "Updated mission"

            # Fields omitted from PATCH must remain unchanged.
            assert updated["city"] == "Denver"
            assert updated["state"] == "Colorado"
            assert updated["status"] == "pending"

            # Fetch the organization again to verify persistence.
            get_response = await client.get(
                f"/admin/organizations/{organization_id}"
            )

            assert get_response.status_code == 200

            saved = get_response.json()

            assert saved["name"] == "Updated Community Organization"
            assert saved["slug"] == "updated-community-organization"
            assert saved["mission"] == "Updated mission"
            assert saved["city"] == "Denver"

    finally:
        app.dependency_overrides.clear()


@pytest.mark.asyncio
async def test_admin_get_missing_organization_returns_404(db_session):
    async def override_get_db_session():
        yield db_session

    app.dependency_overrides[get_db_session] = override_get_db_session

    try:
        admin = await register_user(
            db_session,
            email="missing-org-admin@example.com",
            password="secure-password",
        )
        admin.role = UserRole.ADMIN
        await db_session.commit()

        transport = ASGITransport(app=app)

        async with AsyncClient(
            transport=transport,
            base_url="http://test",
        ) as client:
            login_response = await client.post(
                "/auth/login",
                json={
                    "email": "missing-org-admin@example.com",
                    "password": "secure-password",
                },
            )

            assert login_response.status_code == 200

            missing_id = uuid4()

            response = await client.get(
                f"/admin/organizations/{missing_id}"
            )

            assert response.status_code == 404
            assert response.json() == {
                "detail": "Organization not found."
            }

    finally:
        app.dependency_overrides.clear()
        
@pytest.mark.asyncio
async def test_admin_cannot_suspend_pending_organization(db_session):
    async def override_get_db_session():
        yield db_session

    app.dependency_overrides[get_db_session] = override_get_db_session

    try:
        admin = await register_user(
            db_session,
            email="invalid-transition-admin@example.com",
            password="secure-password",
        )
        admin.role = UserRole.ADMIN
        await db_session.commit()

        organization = await create_organization(
            db_session,
            OrganizationCreate(
                name="Pending Transition Test Organization",
            ),
        )

        organization_id = organization.id

        transport = ASGITransport(app=app)

        async with AsyncClient(
            transport=transport,
            base_url="http://test",
        ) as client:
            login_response = await client.post(
                "/auth/login",
                json={
                    "email": "invalid-transition-admin@example.com",
                    "password": "secure-password",
                },
            )

            assert login_response.status_code == 200

            suspend_response = await client.post(
                f"/admin/organizations/{organization_id}/suspend"
            )

            assert suspend_response.status_code == 409
            assert suspend_response.json() == {
                "detail": (
                    "Cannot transition organization "
                    "from pending to suspended."
                )
            }

            # Verify the rejected operation didn't change the status.
            get_response = await client.get(
                f"/admin/organizations/{organization_id}"
            )

            assert get_response.status_code == 200
            assert get_response.json()["status"] == "pending"

    finally:
        app.dependency_overrides.clear()