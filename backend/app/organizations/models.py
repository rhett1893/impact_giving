from datetime import datetime, timezone
from uuid import UUID, uuid4
from sqlalchemy import DateTime, Enum, ForeignKey, String, Text
from sqlalchemy.orm import Mapped, mapped_column
from app.database import Base
from .enums import OrganizationStatus

class Organization(Base):
    __tablename__ = "organizations"
    
    id: Mapped[UUID] = mapped_column(
        primary_key=True,
        default=uuid4,
    )
    
    name: Mapped[str] = mapped_column(
        String(255),
        nullable=False,
    )
    
    slug: Mapped[str] = mapped_column(
        String(255),
        nullable=False,
        unique=True,
    )
    
    description: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
    )
    
    mission: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
    )
    
    website_url: Mapped[str | None] = mapped_column(
        String(2048),
        nullable=True,
    )
    
    logo_url: Mapped[str | None] = mapped_column(
        String(2048),
        nullable=True,
    )
    
    city: Mapped[str | None] = mapped_column(
        String(100),
        nullable=True,
    )
    
    state: Mapped[str | None] = mapped_column(
        String(100),
        nullable=True,
    )
    
    country: Mapped[str | None] = mapped_column(
        String(100),
        nullable=False,
        default="United States",
    )
    
    status: Mapped[OrganizationStatus] = mapped_column(
        Enum(
            OrganizationStatus,
            name="organization_status",
        ),
        nullable=False,
        default=OrganizationStatus.PENDING,
    )
    
    approved_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
    )
    
    approved_by_user_id: Mapped[UUID | None] = mapped_column(
        ForeignKey("users.id"),
        nullable=True,
    )
    
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
    )
    
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
    ) 