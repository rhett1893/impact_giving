from uuid import UUID
from pydantic import BaseModel, ConfigDict, Field

class ProfileResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    user_id: UUID
    first_name: str | None
    last_name: str | None
    display_name: str | None
    bio: str | None
    location: str | None

class ProfileUpdateRequest(BaseModel):
    first_name: str | None = Field(
        default=None,
        max_length=100,
    )
    last_name: str | None = Field(
        default=None,
        max_length=100,
    )
    display_name: str | None = Field(
        default=None,
        max_length=100,
    )
    bio: str | None = None
    location: str | None = Field(
        default=None,
        max_length=255,
    )