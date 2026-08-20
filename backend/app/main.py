from fastapi import FastAPI
from app.auth.router import router as auth_router

from sqlalchemy import text

from app.database import engine


app = FastAPI(title="Impact Giving API")
app.include_router(auth_router)

@app.get("/health")
def health_check():
    return {"status": "healthy"}


@app.get("/health/database")
async def database_health_check():
    async with engine.connect() as connection:
        result = await connection.execute(text("SELECT 1"))

    return {"database": result.scalar_one()}
