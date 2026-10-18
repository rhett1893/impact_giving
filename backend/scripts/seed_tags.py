from app.organizations.models import Tag
import asyncio
from sqlalchemy import select
from app.database import AsyncSessionLocal, engine
from app.organizations.models import Tag

INITIAL_TAGS = [
    ("Food Security", "food-security"),
    ("Housing", "housing"),
    ("Healthcare", "healthcare"),
    ("Education", "education"),
    ("Environmental Conservation", "environmental-conservation"),
    ("Animal Welfare", "animal-welfare"),
    ("Poverty Relief", "poverty-relief"),
    ("Community Development", "community-development"),
    ("Disaster Relief", "disaster-relief"),
    ("Medical Debt Relief", "medical-debt-relief"),
]

async def seed_tags() -> None:
    async with AsyncSessionLocal() as session:
        result = await session.execute(
            select(Tag.slug)
        )

        existing_slugs = set(result.scalars().all())
        added = 0

        for name, slug in INITIAL_TAGS:
            if slug in existing_slugs:
                continue

            session.add(
                Tag(
                    name=name,
                    slug=slug,
                )
            )
            added += 1

        await session.commit()

        print(f"Tag seeding complete. Added {added} new tags.")


async def main() -> None:
    try:
        await seed_tags()
    finally:
        await engine.dispose()


if __name__ == "__main__":
    asyncio.run(main())
    