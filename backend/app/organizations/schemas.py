from datetime import datetime
from urllib.parse import urlsplit
from uuid import UUID
from .enums import OrganizationStatus, OrganizationType
from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    field_validator,
    model_validator,
)

class TagCreate(BaseModel):
    name: str = Field(
        min_length=1,
        max_length=100,
    )

    @field_validator("name")
    @classmethod
    def normalize_name(cls, value: str) -> str:
        name = " ".join(value.split())

        if not name:
            raise ValueError("Tag name cannot be empty.")

        return name
    
class TagResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: UUID
    name: str
    slug: str

def normalize_organization_name(value: str) -> str:
    name = " ".join(value.split())

    if not name:
        raise ValueError("Organization name cannot be empty.")

    if len(name) > 200:
        raise ValueError(
            "Organization name cannot exceed 200 characters."
        )

    return name

def normalize_optional_url(value: str | None) -> str | None:
    if value is None:
        return None

    url = value.strip()

    if not url:
        return ""

    if len(url) > 2048:
        raise ValueError("URL cannot exceed 2048 characters.")

    if any(character.isspace() for character in url):
        raise ValueError("URL cannot contain whitespace.")

    try:
        parsed = urlsplit(url)
        valid_hostname = parsed.hostname is not None
        valid_port = parsed.port is None or 0 < parsed.port <= 65535
    except ValueError:
        raise ValueError("Invalid URL.") from None

    if parsed.scheme not in {"http", "https"} or not valid_hostname or not valid_port:
        raise ValueError("URL must be a valid HTTP or HTTPS address.")

    return url

class OrganizationCreate(BaseModel):
    name: str = Field(min_length=1, max_length=200)
    description: str | None = Field(default=None, max_length=5000)
    mission: str | None = Field(default=None, max_length=5000)
    website_url: str | None = None
    logo_url: str | None = None
    city: str | None = Field(default=None, max_length=100)
    state: str | None = Field(default=None, max_length=100)
    country: str = Field(default="United States", max_length=100)
    organization_type: OrganizationType = OrganizationType.NONPROFIT
    tag_ids: list[UUID] = Field(default_factory=list)

    @field_validator("name")
    @classmethod
    def validate_name(cls, value: str) -> str:
        return normalize_organization_name(value)

    @field_validator("country")
    @classmethod
    def validate_country(cls, value: str) -> str:
        country = value.strip()

        if not country:
            raise ValueError("Country cannot be empty.")

        return country

    @field_validator("city", "state")
    @classmethod
    def normalize_location(cls, value: str | None) -> str | None:
        return value.strip() if value is not None else None

    @field_validator("website_url", "logo_url")
    @classmethod
    def validate_urls(cls, value: str | None) -> str | None:
        return normalize_optional_url(value)


class OrganizationUpdate(BaseModel):
    name: str | None = Field(default=None, max_length=200)
    description: str | None = Field(default=None, max_length=5000)
    mission: str | None = Field(default=None, max_length=5000)
    website_url: str | None = None
    logo_url: str | None = None
    city: str | None = Field(default=None, max_length=100)
    state: str | None = Field(default=None, max_length=100)
    country: str | None = Field(default=None, max_length=100)
    organization_type: OrganizationType | None = None
    tag_ids: list[UUID] | None = None

    @field_validator("name")
    @classmethod
    def validate_name(cls, value: str | None) -> str | None:
        if value is None:
            return None

        return normalize_organization_name(value)

    @field_validator("country")
    @classmethod
    def validate_country(cls, value: str | None) -> str | None:
        if value is None:
            return None

        country = value.strip()

        if not country:
            raise ValueError("Country cannot be empty.")

        return country

    @field_validator("city", "state")
    @classmethod
    def normalize_location(cls, value: str | None) -> str | None:
        return value.strip() if value is not None else None

    @model_validator(mode="after")
    def validate_required_fields(self):
        required_fields = {
            "name",
            "country",
            "organization_type",
        }

        for field in required_fields:
            if field in self.model_fields_set and getattr(self, field) is None:
                raise ValueError(f"{field} cannot be null.")

        return self
    
    @field_validator("website_url", "logo_url")
    @classmethod
    def validate_urls(cls, value: str | None) -> str | None:
        return normalize_optional_url(value)


class OrganizationResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: UUID
    name: str
    slug: str
    description: str | None
    mission: str | None
    website_url: str | None
    logo_url: str | None
    city: str | None
    state: str | None
    country: str
    organization_type: OrganizationType
    status: OrganizationStatus
    tags: list[TagResponse]
    approved_at: datetime | None
    approved_by_user_id: UUID | None
    created_at: datetime
    updated_at: datetime