import pytest
from pydantic import ValidationError

from app.organizations.schemas import (
    OrganizationCreate,
    OrganizationUpdate,
)


def test_create_rejects_empty_name():
    with pytest.raises(ValidationError):
        OrganizationCreate(name="")


def test_create_rejects_whitespace_only_name():
    with pytest.raises(ValidationError):
        OrganizationCreate(name="   ")


def test_create_normalizes_name():
    organization = OrganizationCreate(
        name="  Denver   Food Bank  "
    )

    assert organization.name == "Denver Food Bank"


def test_create_rejects_name_over_200_characters():
    with pytest.raises(ValidationError):
        OrganizationCreate(name="A" * 201)


def test_create_rejects_blank_country():
    with pytest.raises(ValidationError):
        OrganizationCreate(
            name="Test Organization",
            country="   ",
        )


def test_create_normalizes_location():
    organization = OrganizationCreate(
        name="Test Organization",
        city="  Denver  ",
        state="  Colorado  ",
    )

    assert organization.city == "Denver"
    assert organization.state == "Colorado"


def test_update_rejects_empty_name():
    with pytest.raises(ValidationError):
        OrganizationUpdate(name="")


def test_update_rejects_whitespace_only_name():
    with pytest.raises(ValidationError):
        OrganizationUpdate(name="   ")


@pytest.mark.parametrize(
    "field",
    ["name", "country", "organization_type"],
)
def test_update_rejects_null_required_fields(field):
    with pytest.raises(ValidationError):
        OrganizationUpdate(**{field: None})


def test_update_allows_null_optional_fields():
    update = OrganizationUpdate(
        description=None,
        city=None,
        state=None,
    )

    assert update.description is None
    assert update.city is None
    assert update.state is None


def test_update_normalizes_name():
    update = OrganizationUpdate(
        name="  Updated   Organization  "
    )

    assert update.name == "Updated Organization"


def test_create_rejects_description_over_limit():
    with pytest.raises(ValidationError):
        OrganizationCreate(
            name="Test Organization",
            description="A" * 5001,
        )

@pytest.mark.parametrize(
    "url",
    [
        "example.com",
        "ftp://example.com",
        "javascript:alert(1)",
        "https://",
        "https://example.com/path with spaces",
        "https://example.com:99999",
        "https://" + "a" * 2048 + ".com",
    ],
)
def test_create_rejects_invalid_website_urls(url):
    with pytest.raises(ValidationError):
        OrganizationCreate(
            name="Test Organization",
            website_url=url,
        )


def test_create_accepts_valid_website_url():
    organization = OrganizationCreate(
        name="Test Organization",
        website_url="  https://example.org/about  ",
    )

    assert organization.website_url == "https://example.org/about"


def test_create_allows_empty_urls():
    organization = OrganizationCreate(
        name="Test Organization",
        website_url="",
        logo_url=None,
    )

    assert organization.website_url == ""
    assert organization.logo_url is None


def test_update_rejects_invalid_logo_url():
    with pytest.raises(ValidationError):
        OrganizationUpdate(
            logo_url="not-a-url",
        )


def test_update_accepts_valid_logo_url():
    update = OrganizationUpdate(
        logo_url="https://example.org/logo.png",
    )

    assert update.logo_url == "https://example.org/logo.png"