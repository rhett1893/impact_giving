"""add organization types and tags

Revision ID: b15ba9d15699
Revises: 2c97e312452f
Create Date: 2026-09-09 16:39:25.480262

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'b15ba9d15699'
down_revision: Union[str, Sequence[str], None] = '2c97e312452f'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""

    op.create_table(
        'tags',
        sa.Column('id', sa.Uuid(), nullable=False),
        sa.Column('name', sa.String(length=100), nullable=False),
        sa.Column('slug', sa.String(length=100), nullable=False),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('name'),
        sa.UniqueConstraint('slug'),
    )

    op.create_table(
        'organization_tags',
        sa.Column('organization_id', sa.Uuid(), nullable=False),
        sa.Column('tag_id', sa.Uuid(), nullable=False),
        sa.ForeignKeyConstraint(
            ['organization_id'],
            ['organizations.id'],
            ondelete='CASCADE',
        ),
        sa.ForeignKeyConstraint(
            ['tag_id'],
            ['tags.id'],
            ondelete='CASCADE',
        ),
        sa.PrimaryKeyConstraint(
            'organization_id',
            'tag_id',
        ),
    )

    organization_type = sa.Enum(
        'NONPROFIT',
        'FOUNDATION',
        'COMMUNITY_ORGANIZATION',
        'RELIGIOUS_ORGANIZATION',
        'GOVERNMENT_PROGRAM',
        'OTHER',
        name='organization_type',
    )

    organization_type.create(
        op.get_bind(),
        checkfirst=True,
    )

    op.add_column(
        'organizations',
        sa.Column(
            'organization_type',
            organization_type,
            nullable=False,
            server_default='NONPROFIT',
        ),
    )

    op.alter_column(
        'organizations',
        'organization_type',
        server_default=None,
    )


def downgrade() -> None:
    """Downgrade schema."""

    op.drop_column(
        'organizations',
        'organization_type',
    )

    op.drop_table(
        'organization_tags',
    )

    op.drop_table(
        'tags',
    )

    organization_type = sa.Enum(
        'NONPROFIT',
        'FOUNDATION',
        'COMMUNITY_ORGANIZATION',
        'RELIGIOUS_ORGANIZATION',
        'GOVERNMENT_PROGRAM',
        'OTHER',
        name='organization_type',
    )

    organization_type.drop(
        op.get_bind(),
        checkfirst=True,
    )
