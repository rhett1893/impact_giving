from datetime import datetime
from uuid import UUID
from pydantic import BaseModel, ConfigDict, Field, model_validator
from .enums import OrganizationStatus, OrganizationType
from pydantic import BaseModel, Field, field_validator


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


class OrganizationCreate(BaseModel):
    name: str
    description: str | None = None
    mission: str | None = None
    website_url: str | None = None
    logo_url: str | None = None
    city: str | None = None
    state: str | None = None
    country: str = "United States"
    organization_type: OrganizationType = OrganizationType.NONPROFIT
    tag_ids: list[UUID] = Field(default_factory=list)


class OrganizationUpdate(BaseModel):
    name: str | None = None
    description: str | None = None
    mission: str | None = None
    website_url: str | None = None
    logo_url: str | None = None
    city: str | None = None
    state: str | None = None
    country: str | None = None
    organization_type: OrganizationType | None = None
    tag_ids: list[UUID] | None = None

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