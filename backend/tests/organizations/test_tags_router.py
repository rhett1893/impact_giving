import pytest
from httpx import ASGITransport, AsyncClient

from app.auth.dependencies import get_db_session
from app.main import app
from app.organizations.models import Tag
from app.auth.service import register_user
from app.users.enums import UserRole

@pytest.mark.asyncio
async def test_public_tags_endpoint_returns_tags(db_session):
    async def override_get_db_session():
        yield db_session

    app.dependency_overrides[get_db_session] = override_get_db_session

    try:
        tag = Tag(
            name="Public Tag Router Test",
            slug="public-tag-router-test",
        )

        db_session.add(tag)
        await db_session.commit()

        transport = ASGITransport(app=app)

        async with AsyncClient(
            transport=transport,
            base_url="http://test",
        ) as client:
            response = await client.get("/tags")

    finally:
        app.dependency_overrides.clear()

    assert response.status_code == 200

    tags = response.json()

    assert isinstance(tags, list)
    assert any(
        item["id"] == str(tag.id)
        and item["name"] == "Public Tag Router Test"
        and item["slug"] == "public-tag-router-test"
        for item in tags
    )
    
@pytest.mark.asyncio
async def test_admin_can_create_tag(db_session):
    async def override_get_db_session():
        yield db_session

    app.dependency_overrides[get_db_session] = override_get_db_session

    try:
        admin = await register_user(
            db_session,
            email="admin-create-tag-test@example.com",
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
                    "email": "admin-create-tag-test@example.com",
                    "password": "secure-password",
                },
            )

            assert login_response.status_code == 200

            response = await client.post(
                "/admin/tags",
                json={
                    "name": "Youth Mentorship",
                },
            )

            assert response.status_code == 201

            created_tag = response.json()

            assert created_tag["name"] == "Youth Mentorship"
            assert created_tag["slug"] == "youth-mentorship"
            assert created_tag["id"] is not None

            # Verify the newly created tag is publicly discoverable.
            public_response = await client.get("/tags")

            assert public_response.status_code == 200
            assert any(
                tag["id"] == created_tag["id"]
                for tag in public_response.json()
            )

    finally:
        app.dependency_overrides.clear()


@pytest.mark.asyncio
async def test_create_tag_rejects_unauthenticated_user(db_session):
    async def override_get_db_session():
        yield db_session

    app.dependency_overrides[get_db_session] = override_get_db_session

    try:
        transport = ASGITransport(app=app)

        async with AsyncClient(
            transport=transport,
            base_url="http://test",
        ) as client:
            response = await client.post(
                "/admin/tags",
                json={"name": "Unauthorized Tag Test"},
            )

    finally:
        app.dependency_overrides.clear()

    assert response.status_code == 401
    assert response.json() == {
        "detail": "Authentication required."
    }

@pytest.mark.asyncio
async def test_create_tag_rejects_regular_user(db_session):
    async def override_get_db_session():
        yield db_session

    app.dependency_overrides[get_db_session] = override_get_db_session

    try:
        await register_user(
            db_session,
            email="regular-create-tag-test@example.com",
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
                    "email": "regular-create-tag-test@example.com",
                    "password": "secure-password",
                },
            )

            assert login_response.status_code == 200

            response = await client.post(
                "/admin/tags",
                json={"name": "Regular User Tag Test"},
            )

    finally:
        app.dependency_overrides.clear()

    assert response.status_code == 403
    assert response.json() == {
        "detail": "Administrator access required."
    }

@pytest.mark.asyncio
async def test_create_tag_rejects_duplicate_name(db_session):
    async def override_get_db_session():
        yield db_session

    app.dependency_overrides[get_db_session] = override_get_db_session

    try:
        admin = await register_user(
            db_session,
            email="duplicate-tag-admin@example.com",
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
                    "email": "duplicate-tag-admin@example.com",
                    "password": "secure-password",
                },
            )
            assert login_response.status_code == 200

            first_response = await client.post(
                "/admin/tags",
                json={"name": "Duplicate Name Test"},
            )
            assert first_response.status_code == 201

            duplicate_response = await client.post(
                "/admin/tags",
                json={"name": "Duplicate Name Test"},
            )

            assert duplicate_response.status_code == 409
            assert duplicate_response.json() == {
                "detail": "A tag with this name or slug already exists."
            }
            
            first_slug_response = await client.post(
                "/admin/tags",
                json={"name": "Youth & Family"},
            )
            assert first_slug_response.status_code == 201

            duplicate_slug_response = await client.post(
                "/admin/tags",
                json={"name": "Youth Family"},
            )
            assert duplicate_slug_response.status_code == 409

    finally:
        app.dependency_overrides.clear()
    

@pytest.mark.asyncio
async def test_create_tag_rejects_invalid_name(db_session):
    async def override_get_db_session():
        yield db_session

    app.dependency_overrides[get_db_session] = override_get_db_session

    try:
        admin = await register_user(
            db_session,
            email="invalid-tag-admin@example.com",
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
                    "email": "invalid-tag-admin@example.com",
                    "password": "secure-password",
                },
            )
            assert login_response.status_code == 200

            invalid_names = [
                "",
                "   ",
                "A" * 101,
                "!!!",
            ]

            for name in invalid_names:
                response = await client.post(
                    "/admin/tags",
                    json={"name": name},
                )

                assert response.status_code == 422, (
                    f"Expected 422 for {name!r}, "
                    f"got {response.status_code}"
                )

    finally:
        app.dependency_overrides.clear()