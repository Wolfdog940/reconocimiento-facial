"""Permiso de acceso facial individual. Las fichas anteriores quedan sin permiso."""

import sqlalchemy as sa
from alembic import op

revision = "0002"
down_revision = "0001"


def upgrade():
    op.add_column("people", sa.Column("admin_grant", sa.LargeBinary, nullable=True))


def downgrade():
    op.drop_column("people", "admin_grant")
