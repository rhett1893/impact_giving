import pytest
from httpx import ASGITransport, AsyncClient

from app.auth.router import get_db_session
from app.auth.service import register_user
from app.main import app

@pytest.mark.asyncio
async def test_get_profile_returns_empty_profile_for_new_user(db_session):
    async def override_get_db_session():
        yield db_session

    app.dependency_overrides[get_db_session] = override_get_db_session

    try:
        await register_user(
            db_session,
            email="profile_empty@example.com",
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
                    "email": "profile_empty@example.com",
                    "password": "secure-password",
                },
            )

            assert login_response.status_code == 200

            response = await client.get("/profile")

    finally:
        app.dependency_overrides.clear()

    assert response.status_code == 200

    body = response.json()

    assert body["first_name"] is None
    assert body["last_name"] is None
    assert body["display_name"] is None
    assert body["bio"] is None
    assert body["location"] is None


@pytest.mark.asyncio
async def test_patch_profile_creates_profile(db_session):
    async def override_get_db_session():
        yield db_session

    app.dependency_overrides[get_db_session] = override_get_db_session

    try:
        await register_user(
            db_session,
            email="profile_patch_empty@example.com",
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
                    "email": "profile_patch_empty@example.com",
                    "password": "secure-password",
                },
            )

            assert login_response.status_code == 200

            response = await client.patch(
                "/profile",
                json={
                    "first_name":"Rhett",
                    "display_name": "rhett",
                    "location": "Denver",
                },
            )

    finally:
        app.dependency_overrides.clear()

    assert response.status_code == 200

    body = response.json()

    assert body["first_name"] == "Rhett"
    assert body["display_name"] == "rhett"
    assert body["location"] == "Denver"


@pytest.mark.asyncio
async def test_patch_profile_preserves_unset_fields(db_session):
    async def override_get_db_session():
        yield db_session

    app.dependency_overrides[get_db_session] = override_get_db_session

    try:
        await register_user(
            db_session,
            email="profile_partial@example.com",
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
                    "email": "profile_partial@example.com",
                    "password": "secure-password",
                },
            )

            assert login_response.status_code == 200

            first_response = await client.patch(
                "/profile",
                json={
                    "first_name":"Rhett",
                    "last_name": "Hanscom",
                    "location": "Denver",
                },
            )

            assert first_response.status_code == 200

            second_response = await client.patch(
                "/profile",
                json={
                    "bio": "Building Impact Giving."
                }
            )

    finally:
        app.dependency_overrides.clear()

    assert second_response.status_code == 200

    body = second_response.json()

    assert body["first_name"] == "Rhett"
    assert body["last_name"] == "Hanscom"
    assert body["location"] == "Denver"
    assert body["bio"] == "Building Impact Giving."


@pytest.mark.asyncio
async def test_get_profile_rejects_unauthenticated_user(db_session):
    async def override_get_db_session():
        yield db_session

    app.dependency_overrides[get_db_session] = override_get_db_session

    try:

        transport = ASGITransport(app=app)

        async with AsyncClient(
            transport=transport,
            base_url="http://test",
        ) as client: 
            response = await client.get("/profile")

    finally:
        app.dependency_overrides.clear()

    assert response.status_code == 401
    assert response.json() == {
        "detail": "Authentication required."
    }