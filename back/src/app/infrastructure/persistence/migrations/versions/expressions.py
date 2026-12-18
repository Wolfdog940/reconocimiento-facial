"""Recuentos cifrados de expresiones. Las fichas anteriores empiezan sin datos."""

import sqlalchemy as sa
from alembic import op

revision = "0003"
down_revision = "0002"


def upgrade():
    op.add_column("people", sa.Column("expressions", sa.LargeBinary, nullable=True))


def downgrade():
    op.drop_column("people", "expressions")
