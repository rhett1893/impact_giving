import pytest
from httpx import ASGITransport, AsyncClient

from app.auth.router import get_db_session
from app.auth.service import register_user
from app.main import app

@pytest.mark.asyncio
async def test_get_dashboard_returns_authenticated_user_data(db_session):
    async def override_get_db_session():
        yield db_session

    app.dependency_overrides[get_db_session] = override_get_db_session

    try:
        await register_user(
            db_session,
            email="dashboard_user@example.com",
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
                    "email": "dashboard_user@example.com",
                    "password": "secure-password",
                },
            )

            assert login_response.status_code == 200

            response = await client.get("/dashboard")

    finally:
        app.dependency_overrides.clear()

    assert response.status_code == 200

    body = response.json()

    assert body["email"] == "dashboard_user@example.com"
    assert body["display_name"] == None 
    assert body["donation_total"] == 0.0
    assert body["impact_score"] == 0
    assert body["recent_activity"] == []
    assert body["upcoming_events"] == []
    assert body["favorite_charities"] == []


@pytest.mark.asyncio
async def test_get_dashboard_rejects_unauthenticated_user_data(db_session):
    async def override_get_db_session():
        yield db_session

    app.dependency_overrides[get_db_session] = override_get_db_session

    try:

        transport = ASGITransport(app=app)

        async with AsyncClient(
            transport=transport,
            base_url="http://test",
        ) as client:
            response = await client.get("/dashboard")

    finally:
        app.dependency_overrides.clear()

    assert response.status_code == 401
    assert response.json() == {
        "detail": "Authentication required."
    }

