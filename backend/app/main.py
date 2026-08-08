from fastapi import FastAPI
from sqlalchemy import text

from app.database import engine


app = FastAPI(title="Impact Giving API")


@app.get("/health")
def health_check():
    return {"status": "healthy"}


@app.get("/health/database")
async def database_health_check():
    async with engine.connect() as connection:
        result = await connection.execute(text("SELECT 1"))

    return {"database": result.scalar_one()}