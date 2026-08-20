# from uuid import UUID
# from sqlalchemy import Enum, String, Text
from sqlalchemy import Uuid, select
from app.users.enums import AccountStatus, DonorType, UserRole
from app.users.models import DonorProfile, User, UserProfile

from datetime import datetime
from uuid import UUID

import pytest


def test_user_table_configuration():
    assert User.__tablename__ == "users"

    columns = User.__table__.columns

    # assert isinstance(columns.id.type, type(User.__table__.c.id.type))
    assert columns.id.primary_key
    # assert columns.id.type.__class__.__name__ == "UUID"
    assert isinstance(columns.id.type, Uuid)

    assert columns.email.unique
    assert not columns.email.nullable

    assert columns.password_hash.type.length == 255
    assert not columns.password_hash.nullable

    assert not columns.role.nullable
    assert not columns.status.nullable
    assert not columns.created_at.nullable
    assert not columns.updated_at.nullable

def test_user_profile_table_configuration():
    assert UserProfile.__tablename__ == "user_profiles"

    columns = UserProfile.__table__.columns

    assert columns.id.primary_key
    assert columns.user_id.unique
    assert not columns.user_id.nullable
    assert not columns.first_name.nullable
    assert not columns.last_name.nullable
    assert columns.display_name.nullable
    assert columns.bio.nullable
    assert columns.location.nullable

def test_donor_profile_table_configuration():
    assert DonorProfile.__tablename__ == "donor_profiles"

    columns = DonorProfile.__table__.columns

    assert columns.id.primary_key
    assert columns.user_id.unique
    assert not columns.user_id.nullable
    assert not columns.donor_type.nullable

def test_user_role_values():
    assert UserRole.USER.value == "user"
    assert UserRole.ADMIN.value == "admin"

def test_account_status_values():
    assert AccountStatus.ACTIVE.value == "active"
    assert AccountStatus.SUSPENDED.value == "suspended"
    assert AccountStatus.DEACTIVATED.value == "deactivated"

def test_donor_type_values():
    assert DonorType.GENERAL.value == "general"
    assert DonorType.HVD.value == "hvd"

def test_user_relationships():
    assert User.profile.property.uselist is False
    assert User.donor_profile.property.uselist is False
    assert User.profile.property.back_populates == "user"
    assert User.donor_profile.property.back_populates == "user"

def test_user_profile_foreign_key():
    foreign_key = next(iter(UserProfile.__table__.foreign_keys))
    assert foreign_key.target_fullname == "users.id"
    assert foreign_key.ondelete == "CASCADE"

def test_donor_profile_foreign_key():
    foreign_key = next(iter(DonorProfile.__table__.foreign_keys))
    assert foreign_key.target_fullname == "users.id"
    assert foreign_key.ondelete == "CASCADE"

def test_user_defaults():
    role_default = User.__table__.c.role.default
    status_default = User.__table__.c.status.default
    
    assert role_default.arg == UserRole.USER
    assert status_default.arg == AccountStatus.ACTIVE

    # user = User(
    #     email="test@example.com", 
    #     password_hash="hashed_password",
    # )

    # assert user.role == UserRole.USER
    # assert user.status == AccountStatus.ACTIVE

def test_donor_profile_defaults():
    donor_type_default = DonorProfile.__table__.c.donor_type.default
    assert donor_type_default.arg == DonorType.GENERAL

def test_user_uuid_default():
    uuid_default = User.__table__.c.id.default
    generated_id = uuid_default.arg(None)
    assert isinstance(generated_id, UUID)

def test_donor_profile_uuid_default():
    uuid_default = DonorProfile.__table__.c.id.default
    generated_id = uuid_default.arg(None)
    assert isinstance(generated_id, UUID)

def test_user_timestamp_defaults():
    created_at_default = User.__table__.c.created_at.default
    updated_at_default = User.__table__.c.updated_at.default

    generated_created_at = created_at_default.arg(None)
    generated_updated_at = updated_at_default.arg(None)

    assert isinstance(generated_created_at, datetime)
    assert isinstance(generated_updated_at, datetime)

    assert generated_created_at
    assert generated_updated_at\


#test the user -> userprofile (and userprofile -> user) relationships and persistence
@pytest.mark.asyncio
async def test_user_can_be_persisted(db_session):
    user = User(
        email = "user-test@example.com",
        password_hash = "hashed-password",
    )

    db_session.add(user)
    await db_session.commit()
    await db_session.refresh(user)

    assert user.id is not None
    assert user.email == "user-test@example.com"
    assert user.password_hash == "hashed-password"

@pytest.mark.asyncio
async def test_user_profile_can_be_persisted(db_session):
    user = User(
        email = "user-profile-test@example.com",
        password_hash = "hashed-password",
    )

    profile = UserProfile(
        first_name = "Test",
        last_name = "User"
    )

    user.profile = profile

    db_session.add(user)
    await db_session.commit()

    result = await db_session.execute(
        select(User).where(User.id == user.id)
    )

    saved_user = result.scalar_one()

    assert saved_user.id is not None
    assert saved_user.profile is not None
    assert saved_user.profile.first_name == "Test"
    assert saved_user.profile.last_name == "User"
    assert saved_user.profile.user_id == user.id


@pytest.mark.asyncio
async def test_donor_profile_can_be_persisted(db_session):
    user = User(
        email = "donor-test@example.com",
        password_hash = "hashed-password",
    )

    donor_profile = DonorProfile()

    user.donor_profile = donor_profile

    db_session.add(user)
    await db_session.commit()
    # await db_session.refresh(user)

    result = await db_session.execute(
        select(User).where(User.id == user.id)
    )

    saved_user = result.scalar_one()


    assert saved_user.donor_profile is not None
    assert saved_user.donor_profile.donor_type == DonorType.GENERAL
    assert saved_user.donor_profile.user_id == user.id