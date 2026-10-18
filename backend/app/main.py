from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import text

from app.auth.router import router as auth_router
from app.users.router import router as profile_router
from app.database import engine
from app.users.dashboard_router import router as dashboard_router
from app.organizations.router import router as organizations_router
from app.organizations.admin_router import router as admin_organizations_router
from app.organizations.tags_router import router as tags_router
from app.organizations.admin_tags_router import (
    router as admin_tags_router,
)

app = FastAPI(title="Impact Giving API")

# CIRCLE-BACK local area network level security -- needs updating before live version exposed
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth_router)
app.include_router(profile_router)
app.include_router(dashboard_router)
app.include_router(organizations_router)
app.include_router(admin_organizations_router)
app.include_router(tags_router)
app.include_router(admin_tags_router)

@app.get("/health")
def health_check():
    return {"status": "healthy"}

@app.get("/health/database")
async def database_health_check():
    async with engine.connect() as connection:
        result = await connection.execute(text("SELECT 1"))

    return {"database": result.scalar_one()}
