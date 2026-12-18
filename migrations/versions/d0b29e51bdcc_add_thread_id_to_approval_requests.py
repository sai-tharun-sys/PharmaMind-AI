"""add_thread_id_to_approval_requests

Revision ID: d0b29e51bdcc
Revises: e1757ff1c560
Create Date: 2026-12-13 14:41:31.375319

"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# Revision identifiers
revision: str = "d0b29e51bdcc"
down_revision: Union[str, Sequence[str], None] = "e1757ff1c560"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Add thread_id to approval_requests."""

    op.add_column(
        "approval_requests",
        sa.Column(
            "thread_id",
            sa.String(length=100),
            nullable=True,
        ),
    )

    op.create_unique_constraint(
        "uq_approval_requests_thread_id",
        "approval_requests",
        ["thread_id"],
    )


def downgrade() -> None:
    """Remove thread_id from approval_requests."""

    op.drop_constraint(
        "uq_approval_requests_thread_id",
        "approval_requests",
        type_="unique",
    )

    op.drop_column(
        "approval_requests",
        "thread_id",
    )