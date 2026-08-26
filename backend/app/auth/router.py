from fastapi import (
    APIRouter, 
    Cookie, 
    Depends, 
    HTTPException, 
    Response, 
    status
)
# from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from sqlalchemy.ext.asyncio import AsyncSession

from sqlalchemy import select

from app.auth.schemas import (
    RegisterRequest, 
    UserResponse,
    LoginRequest,
    # TokenResponse,
)

from app.auth.security import create_access_token, decode_access_token
from app.auth.service import (
    EmailAlreadyRegisteredError,
    InvalidCredentialsError,
    authenticate_user,
    register_user,
)
from app.database import AsyncSessionLocal 
from app.users.models import User

# CIRCLE-BACK  --- these should be env variables
AUTH_COOKIE_NAME = "impact_giving_access_token"
AUTH_COOKIE_MAX_AGE = 30 * 60

router = APIRouter(
    prefix = "/auth", 
    tags = ["auth"]
)

# replaced with cookies 
# bearer_scheme = HTTPBearer(auto_error = False)

async def get_db_session():
    async with AsyncSessionLocal() as session:
        yield session

@router.post(
    "/register",
    response_model = UserResponse,
    status_code = status.HTTP_201_CREATED,
)
async def register(
    payload: RegisterRequest, 
    session: AsyncSession = Depends(get_db_session),
):
    try:
        user = await register_user(
            session, 
            email = payload.email, 
            password = payload.password,
        )
    except EmailAlreadyRegisteredError:
        raise HTTPException(
            status_code = status.HTTP_409_CONFLICT,
            detail = "Email is already registered."
        )

    return user

# # Login before cookies
# @router.post(
#     "/login",
#     response_model=TokenResponse,
# )
# async def login(
#     payload : LoginRequest,
#     session: AsyncSession = Depends(get_db_session),
# ):
#     try:
#         user = await authenticate_user(
#             session,
#             email = payload.email,
#             password = payload.password,
#         )
#     except InvalidCredentialsError:
#         raise HTTPException(
#             status_code = status.HTTP_401_UNAUTHORIZED,
#             detail = "Invalid email or password.",
#         )

#     access_token = create_access_token(user.id)

#     return TokenResponse(
#         access_token = access_token,
#     )

# CIRCLE-BACK --- need to CREATE SECURE HTTPS COOKIES -- THESE ARE FOR LOCAL NETWORK ONLY! LOCAL ONLY!
@router.post(
    "/login",
    response_model=UserResponse,
)
async def login(
    payload : LoginRequest,
    response : Response,
    session: AsyncSession = Depends(get_db_session),
):
    try:
        user = await authenticate_user(
            session,
            email = payload.email,
            password = payload.password,
        )
    except InvalidCredentialsError:
        raise HTTPException(
            status_code = status.HTTP_401_UNAUTHORIZED,
            detail = "Invalid email or password.",
        )

    access_token = create_access_token(user.id)

    # return TokenResponse(
    #     access_token = access_token,
    # )
    response.set_cookie(
        key = AUTH_COOKIE_NAME,
        value = access_token,
        httponly = True,
        secure = False,
        samesite = "lax",
        max_age = AUTH_COOKIE_MAX_AGE,
        path = "/",
    )

    return user

# # type 1 - before cookies were enabled
# async def get_current_user(
#         credentials : HTTPAuthorizationCredentials | None = Depends(bearer_scheme),
#         session : AsyncSession = Depends(get_db_session),
# ) -> User:
#     if credentials is None:
#         raise HTTPException(
#             status_code = status.HTTP_401_UNAUTHORIZED,
#             detail = "Authentication required.",
#         )

#     try:
#         user_id = decode_access_token(credentials.credentials)
#     except Exception:
#         raise HTTPException(
#             status_code = status.HTTP_401_UNAUTHORIZED,
#             detail = "Invalid or expired token.",
#         )
#     result = await session.execute(
#         select(User).where(User.id == user_id)
#     )
#     user = result.scalar_one_or_none()

#     if user is None:
#         raise HTTPException(
#             status_code=status.HTTP_401_UNAUTHORIZED,
#             detail = "Invalid or expired token.",
#         )

#     return user

async def get_current_user(
    access_token: str | None = Cookie(
        default = None,
        alias = AUTH_COOKIE_NAME,
    ),
    session: AsyncSession = Depends(get_db_session),
) -> User:
    if access_token is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail = "Authentication required.",
        )
    try:
        user_id = decode_access_token(access_token)
    except Exception:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail = "Invalid or expired token.",
        )
    result = await session.execute(
        select(User).where(User.id == user_id)
    )

    user = result.scalar_one_or_none()

    if user is None:
        raise HTTPException(
            status_code = status.HTTP_401_UNAUTHORIZED,
            detail = "Invalid or expired token.",
        )
    return user


@router.post(
    "/logout",
    status_code = status.HTTP_204_NO_CONTENT,
)
async def logout(response: Response):
    response.delete_cookie(
        key = AUTH_COOKIE_NAME,
        path = "/",
    )


@router.get(
    "/me",
    response_model = UserResponse,
)
async def current_user(
    user: User = Depends(get_current_user),
):
    return user


