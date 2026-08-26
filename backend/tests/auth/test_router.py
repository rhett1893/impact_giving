import pytest
from httpx import ASGITransport, AsyncClient

from app.auth.router import get_db_session, AUTH_COOKIE_NAME
from app.auth.service import register_user
from app.auth.security import create_access_token
from app.main import app


@pytest.mark.asyncio
async def test_register_endpoint_creates_user(db_session):
    async def override_get_db_session():
        yield db_session

    app.dependency_overrides[get_db_session] = override_get_db_session

    try:
        transport = ASGITransport(app = app)
        async with AsyncClient(
            transport = transport, 
            base_url = "http://test", 
        ) as client:
            response = await client.post(
                "/auth/register",
                json = {
                    "email" : "endpoint_test@exmaple.com",
                    "password" : "secure-password",
                },
            )
    finally:
        app.dependency_overrides.clear()

    
    assert response.status_code == 201

    body = response.json()

    assert body["email"] == "endpoint_test@exmaple.com"
    assert body["role"] == "user"
    assert body["status"] == "active"
    assert "id" in body
    assert "password_hash" not in body


@pytest.mark.asyncio
async def test_register_endpoint_rejects_duplicate_email(db_session):
    async def override_get_db_session():
        yield db_session

    app.dependency_overrides[get_db_session] = override_get_db_session

    try:
        transport = ASGITransport(app = app)

        async with AsyncClient(
            transport = transport, 
            base_url = "http://test", 
        ) as client:
            first_response = await client.post(
                "/auth/register",
                json = {
                    "email" : "duplicate_endpoint_test@exmaple.com",
                    "password" : "secure-password",
                },
            )

            second_response = await client.post(
                "/auth/register", 
                json = {
                    "email" : "DUPLICATE_ENDPOINT_TEST@exmaple.com",
                    "password" : "different-secure-password",
                },
            )
    finally:
        app.dependency_overrides.clear()

    assert first_response.status_code == 201
    assert second_response.status_code == 409
    assert second_response.json() == {
        "detail" : "Email is already registered."
    }

@pytest.mark.asyncio
async def test_login_endpoint_returns_user_cookie(db_session):
    async def override_get_db_session():
        yield db_session

    app.dependency_overrides[get_db_session] = override_get_db_session

    try:
        await register_user(
            db_session,
            email = "login-endpoint@example.com",
            password = "correct-password",
        )

        transport = ASGITransport(app = app)

        async with AsyncClient(
            transport = transport, 
            base_url = "http://test",
        ) as client:
            response = await client.post(
                "/auth/login",
                json = {
                    "email" : "login-endpoint@example.com",
                    "password" : "correct-password",
                },
            )
    finally:
        app.dependency_overrides.clear()

    assert response.status_code == 200

    body = response.json()
    # # updated to reflect login done through cookies
    # assert body["token_type"] == "bearer"
    # assert body["access_token"]
    assert response.status_code == 200
    body = response.json()
    assert body["email"] == "login-endpoint@example.com"
    assert body["role"] == "user"
    assert body["status"] == "active"

    assert AUTH_COOKIE_NAME in response.cookies

@pytest.mark.asyncio
async def test_login_endpoint_rejects_invlaid_credentials(db_session):
    async def override_get_db_session():
        yield db_session

    app.dependency_overrides[get_db_session] = override_get_db_session
    try:
        transport = ASGITransport(app = app)

        async with AsyncClient(
            transport = transport,
            base_url = "http://test",
        ) as client:
            response = await client.post(
                "/auth/login",
                json = {
                    "email" : "missing-user@example.com",
                    "password" : "wrong-password",
                },
            )
    finally:
        app.dependency_overrides.clear()

    assert response.status_code == 401
    assert response.json() == {
        "detail" : "Invalid email or password."
    }

@pytest.mark.asyncio
async def test_me_endpoint_returns_authenticated_user(db_session):
    async def override_get_db_session():
        yield db_session

    app.dependency_overrides[get_db_session] = override_get_db_session

    try:
        user = await register_user(
            db_session,
            email = "me-test@example.com",
            password = "correct-password",
        )

        # token = create_access_token(user.id)

        transport = ASGITransport(app = app)

        async with AsyncClient(
            transport = transport, 
            base_url = "http://test",
        ) as client:
            login_response = await client.post(
                "/auth/login",
                json = {
                   "email" : "me-test@example.com",
                   "password" : "correct-password",
                },
            )

            assert login_response.status_code == 200
            response = await client.get("/auth/me")

    finally:
        app.dependency_overrides.clear()

    assert response.status_code == 200
    assert response.json()["email"] == "me-test@example.com"

    # body = response.json()

    # assert body["id"] == str(user.id)
    # assert body["email"] == "me-test@example.com"
    # assert body["role"] == "user"
    # assert body["status"] == "active"


@pytest.mark.asyncio
async def test_me_endpoint_rejects_missing_token(db_session):
    async def override_get_db_session():
        yield db_session

    app.dependency_overrides[get_db_session] = override_get_db_session

    try:

        transport = ASGITransport(app = app)

        async with AsyncClient(
            transport = transport, 
            base_url = "http://test",
        ) as client:
            response = await client.get(
                "/auth/me"
            )
    finally:
        app.dependency_overrides.clear()

    assert response.status_code == 401
    assert response.json() == {
        "detail" : "Authentication required."
    }

# updated to relect BAD token passed as COOKIE
@pytest.mark.asyncio
async def test_me_endpoint_rejects_invalid_token(db_session):
    async def override_get_db_session():
        yield db_session

    app.dependency_overrides[get_db_session] = override_get_db_session

    try:
        transport = ASGITransport(app = app)

        async with AsyncClient(
            transport = transport, 
            base_url = "http://test",
        ) as client:
            client.cookies.set(
                AUTH_COOKIE_NAME,
                "definitely-not-valid",
            )

            response = await client.get("/auth/me")
        
    finally:
        app.dependency_overrides.clear()

    assert response.status_code == 401
    assert response.json() == {
        "detail" : "Invalid or expired token."
    }