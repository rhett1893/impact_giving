import pytest
from httpx import ASGITransport, AsyncClient
from uuid import uuid4
from app.auth.dependencies import get_db_session
from app.main import app
from app.organizations.enums import OrganizationStatus, OrganizationType
from app.organizations.models import Organization, Tag


@pytest.mark.asyncio
async def test_search_organizations_by_name(db_session):
    async def override_get_db_session():
        yield db_session

    app.dependency_overrides[get_db_session] = override_get_db_session

    try:
        food_org = Organization(
            name="Denver Food Initiative",
            slug="search-denver-food-initiative",
            description="Community food assistance.",
            mission="Reduce food insecurity.",
            city="Denver",
            state="Colorado",
            country="United States",
            status=OrganizationStatus.APPROVED,
        )

        housing_org = Organization(
            name="Colorado Housing Network",
            slug="search-colorado-housing-network",
            description="Housing assistance.",
            mission="Support stable housing.",
            city="Denver",
            state="Colorado",
            country="United States",
            status=OrganizationStatus.APPROVED,
        )

        db_session.add_all([food_org, housing_org])
        await db_session.commit()

        transport = ASGITransport(app=app)

        async with AsyncClient(
            transport=transport,
            base_url="http://test",
        ) as client:
            response = await client.get(
                "/organizations",
                params={"search": "FOOD"},
            )

        assert response.status_code == 200

        organizations = response.json()
        names = [org["name"] for org in organizations]

        assert names == ["Denver Food Initiative"]

    finally:
        app.dependency_overrides.clear()


@pytest.mark.asyncio
async def test_search_organizations_by_description_and_mission(db_session):
    async def override_get_db_session():
        yield db_session

    app.dependency_overrides[get_db_session] = override_get_db_session

    try:
        description_org = Organization(
            name="Community Support Center",
            slug="search-description-org",
            description="Provides emergency medical assistance.",
            mission="Help local families.",
            city="Denver",
            state="Colorado",
            country="United States",
            status=OrganizationStatus.APPROVED,
        )

        mission_org = Organization(
            name="Regional Assistance Network",
            slug="search-mission-org",
            description="Provides community resources.",
            mission="Improve access to medical care.",
            city="Denver",
            state="Colorado",
            country="United States",
            status=OrganizationStatus.APPROVED,
        )

        unrelated_org = Organization(
            name="Environmental Action Group",
            slug="search-unrelated-org",
            description="Protects local wildlife.",
            mission="Conserve natural habitats.",
            city="Denver",
            state="Colorado",
            country="United States",
            status=OrganizationStatus.APPROVED,
        )

        db_session.add_all([
            description_org,
            mission_org,
            unrelated_org,
        ])
        await db_session.commit()

        transport = ASGITransport(app=app)

        async with AsyncClient(
            transport=transport,
            base_url="http://test",
        ) as client:
            response = await client.get(
                "/organizations",
                params={"search": "MEDICAL"},
            )

        assert response.status_code == 200

        names = {org["name"] for org in response.json()}

        assert names == {
            "Community Support Center",
            "Regional Assistance Network",
        }

    finally:
        app.dependency_overrides.clear()

@pytest.mark.asyncio
async def test_search_excludes_unapproved_organizations(db_session):
    async def override_get_db_session():
        yield db_session

    app.dependency_overrides[get_db_session] = override_get_db_session

    try:
        statuses = [
            OrganizationStatus.APPROVED,
            OrganizationStatus.PENDING,
            OrganizationStatus.REJECTED,
            OrganizationStatus.SUSPENDED,
        ]

        organizations = [
            Organization(
                name=f"Medical Support {status.value}",
                slug=f"search-visibility-{status.value}",
                description="Provides medical assistance.",
                mission="Improve healthcare access.",
                city="Denver",
                state="Colorado",
                country="United States",
                status=status,
            )
            for status in statuses
        ]

        db_session.add_all(organizations)
        await db_session.commit()

        transport = ASGITransport(app=app)

        async with AsyncClient(
            transport=transport,
            base_url="http://test",
        ) as client:
            response = await client.get(
                "/organizations",
                params={"search": "medical"},
            )

        assert response.status_code == 200

        results = response.json()

        assert len(results) == 1
        assert results[0]["name"] == "Medical Support approved"
        assert results[0]["status"] == "approved"

    finally:
        app.dependency_overrides.clear()

@pytest.mark.asyncio
async def test_search_with_empty_or_whitespace_query(db_session):
    async def override_get_db_session():
        yield db_session

    app.dependency_overrides[get_db_session] = override_get_db_session

    try:
        approved_org = Organization(
            name="Community Education Center",
            slug="search-empty-query-approved",
            description="Educational programs.",
            mission="Support local students.",
            city="Denver",
            state="Colorado",
            country="United States",
            status=OrganizationStatus.APPROVED,
        )

        pending_org = Organization(
            name="Pending Education Center",
            slug="search-empty-query-pending",
            description="Educational programs.",
            mission="Support local students.",
            city="Denver",
            state="Colorado",
            country="United States",
            status=OrganizationStatus.PENDING,
        )

        db_session.add_all([approved_org, pending_org])
        await db_session.commit()

        transport = ASGITransport(app=app)

        async with AsyncClient(
            transport=transport,
            base_url="http://test",
        ) as client:
            no_search_response = await client.get(
                "/organizations"
            )

            empty_search_response = await client.get(
                "/organizations",
                params={"search": ""},
            )

            whitespace_response = await client.get(
                "/organizations",
                params={"search": "   "},
            )

        assert no_search_response.status_code == 200
        assert empty_search_response.status_code == 200
        assert whitespace_response.status_code == 200

        no_search_names = {
            org["name"] for org in no_search_response.json()
        }
        empty_search_names = {
            org["name"] for org in empty_search_response.json()
        }
        whitespace_names = {
            org["name"] for org in whitespace_response.json()
        }

        assert no_search_names == {"Community Education Center"}
        assert empty_search_names == no_search_names
        assert whitespace_names == no_search_names

    finally:
        app.dependency_overrides.clear()

@pytest.mark.asyncio
async def test_search_returns_no_matches(db_session):
    async def override_get_db_session():
        yield db_session

    app.dependency_overrides[get_db_session] = override_get_db_session

    try:
        org = Organization(
            name="Denver Food Bank",
            slug=f"search-no-match-{uuid4().hex}",
            description="Food assistance.",
            mission="Fight hunger.",
            city="Denver",
            state="Colorado",
            country="United States",
            status=OrganizationStatus.APPROVED,
        )

        db_session.add(org)
        await db_session.commit()

        async with AsyncClient(
            transport=ASGITransport(app=app),
            base_url="http://test",
        ) as client:
            response = await client.get(
                "/organizations",
                params={"search": "xyznonexistent123"},
            )

        assert response.status_code == 200
        assert response.json() == []

    finally:
        app.dependency_overrides.clear()


@pytest.mark.asyncio
async def test_search_treats_sql_wildcards_as_literal_characters(db_session):
    async def override_get_db_session():
        yield db_session

    app.dependency_overrides[get_db_session] = override_get_db_session

    try:
        org = Organization(
            name="Denver Community Support",
            slug=f"search-wildcards-{uuid4().hex}",
            description="Community assistance.",
            mission="Support local residents.",
            city="Denver",
            state="Colorado",
            country="United States",
            status=OrganizationStatus.APPROVED,
        )

        db_session.add(org)
        await db_session.commit()

        async with AsyncClient(
            transport=ASGITransport(app=app),
            base_url="http://test",
        ) as client:
            percent_response = await client.get(
                "/organizations",
                params={"search": "%"},
            )

            underscore_response = await client.get(
                "/organizations",
                params={"search": "_"},
            )

        assert percent_response.status_code == 200
        assert underscore_response.status_code == 200

        assert percent_response.json() == []
        assert underscore_response.json() == []

    finally:
        app.dependency_overrides.clear()


@pytest.mark.asyncio
async def test_filter_organizations_by_city_and_state(db_session):
    async def override_get_db_session():
        yield db_session

    app.dependency_overrides[get_db_session] = override_get_db_session

    try:
        locations = [
            ("Denver Food Network", "Denver", "Colorado"),
            ("Boulder Food Network", "Boulder", "Colorado"),
            ("Denver Texas Network", "Denver", "Texas"),
        ]

        organizations = [
            Organization(
                name=name,
                slug=f"filter-location-{uuid4().hex}",
                description="Community assistance.",
                mission="Support local residents.",
                city=city,
                state=state,
                country="United States",
                status=OrganizationStatus.APPROVED,
            )
            for name, city, state in locations
        ]

        db_session.add_all(organizations)
        await db_session.commit()

        async with AsyncClient(
            transport=ASGITransport(app=app),
            base_url="http://test",
        ) as client:
            response = await client.get(
                "/organizations",
                params={
                    "city": "denver",
                    "state": "COLORADO",
                },
            )

        assert response.status_code == 200

        names = {org["name"] for org in response.json()}
        assert names == {"Denver Food Network"}

    finally:
        app.dependency_overrides.clear()


@pytest.mark.asyncio
async def test_filter_organizations_by_type(db_session):
    async def override_get_db_session():
        yield db_session

    app.dependency_overrides[get_db_session] = override_get_db_session

    try:
        nonprofit = Organization(
            name="Type Filter Nonprofit",
            slug=f"filter-nonprofit-{uuid4().hex}",
            description="Community services.",
            mission="Help residents.",
            city="Denver",
            state="Colorado",
            country="United States",
            organization_type=OrganizationType.NONPROFIT,
            status=OrganizationStatus.APPROVED,
        )

        community = Organization(
            name="Type Filter Community",
            slug=f"filter-community-{uuid4().hex}",
            description="Community services.",
            mission="Help residents.",
            city="Denver",
            state="Colorado",
            country="United States",
            organization_type=OrganizationType.COMMUNITY_ORGANIZATION,
            status=OrganizationStatus.APPROVED,
        )

        db_session.add_all([nonprofit, community])
        await db_session.commit()

        async with AsyncClient(
            transport=ASGITransport(app=app),
            base_url="http://test",
        ) as client:
            response = await client.get(
                "/organizations",
                params={"organization_type": "nonprofit"},
            )

        assert response.status_code == 200

        names = {org["name"] for org in response.json()}
        assert "Type Filter Nonprofit" in names
        assert "Type Filter Community" not in names

    finally:
        app.dependency_overrides.clear()


@pytest.mark.asyncio
async def test_filter_organizations_by_tag(db_session):
    async def override_get_db_session():
        yield db_session

    app.dependency_overrides[get_db_session] = override_get_db_session

    try:
        healthcare_tag = Tag(
            name="Search Test Healthcare",
            slug=f"search-healthcare-{uuid4().hex}",
        )

        education_tag = Tag(
            name="Search Test Education",
            slug=f"search-education-{uuid4().hex}",
        )

        healthcare_org = Organization(
            name="Tag Filter Healthcare",
            slug=f"filter-healthcare-{uuid4().hex}",
            description="Community services.",
            mission="Help residents.",
            city="Denver",
            state="Colorado",
            country="United States",
            status=OrganizationStatus.APPROVED,
            tags=[healthcare_tag],
        )

        education_org = Organization(
            name="Tag Filter Education",
            slug=f"filter-education-{uuid4().hex}",
            description="Community services.",
            mission="Help residents.",
            city="Denver",
            state="Colorado",
            country="United States",
            status=OrganizationStatus.APPROVED,
            tags=[education_tag],
        )

        db_session.add_all([healthcare_org, education_org])
        await db_session.commit()

        async with AsyncClient(
            transport=ASGITransport(app=app),
            base_url="http://test",
        ) as client:
            response = await client.get(
                "/organizations",
                params={"tag": healthcare_tag.slug},
            )

        assert response.status_code == 200

        names = {org["name"] for org in response.json()}
        assert names == {"Tag Filter Healthcare"}

    finally:
        app.dependency_overrides.clear()


@pytest.mark.asyncio
async def test_combined_organization_filters(db_session):
    async def override_get_db_session():
        yield db_session

    app.dependency_overrides[get_db_session] = override_get_db_session

    try:
        healthcare_tag = Tag(
            name="Combined Filter Healthcare",
            slug=f"combined-healthcare-{uuid4().hex}",
        )

        matching_org = Organization(
            name="Denver Medical Assistance",
            slug=f"combined-match-{uuid4().hex}",
            description="Healthcare support.",
            mission="Help Denver residents.",
            city="Denver",
            state="Colorado",
            country="United States",
            organization_type=OrganizationType.NONPROFIT,
            status=OrganizationStatus.APPROVED,
            tags=[healthcare_tag],
        )

        wrong_city = Organization(
            name="Boulder Medical Assistance",
            slug=f"combined-wrong-city-{uuid4().hex}",
            description="Healthcare support.",
            mission="Help Boulder residents.",
            city="Boulder",
            state="Colorado",
            country="United States",
            organization_type=OrganizationType.NONPROFIT,
            status=OrganizationStatus.APPROVED,
            tags=[healthcare_tag],
        )

        pending_org = Organization(
            name="Denver Medical Pending",
            slug=f"combined-pending-{uuid4().hex}",
            description="Healthcare support.",
            mission="Help Denver residents.",
            city="Denver",
            state="Colorado",
            country="United States",
            organization_type=OrganizationType.NONPROFIT,
            status=OrganizationStatus.PENDING,
            tags=[healthcare_tag],
        )

        db_session.add_all([
            matching_org,
            wrong_city,
            pending_org,
        ])
        await db_session.commit()

        async with AsyncClient(
            transport=ASGITransport(app=app),
            base_url="http://test",
        ) as client:
            response = await client.get(
                "/organizations",
                params={
                    "search": "medical",
                    "city": "Denver",
                    "state": "Colorado",
                    "organization_type": "nonprofit",
                    "tag": healthcare_tag.slug,
                },
            )

        assert response.status_code == 200

        names = {org["name"] for org in response.json()}
        assert names == {"Denver Medical Assistance"}

    finally:
        app.dependency_overrides.clear()