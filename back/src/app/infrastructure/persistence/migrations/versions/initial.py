import sqlalchemy as sa
from alembic import op

revision = "0001"
down_revision = None


def upgrade():
    op.create_table(
        "people",
        sa.Column("id", sa.String, primary_key=True),
        sa.Column("name", sa.LargeBinary, nullable=False),
        sa.Column("photo", sa.LargeBinary, nullable=False),
        sa.Column("created", sa.String, nullable=False),
        sa.Column("updated", sa.String, nullable=False),
    )
    op.create_table(
        "samples",
        sa.Column("id", sa.String, primary_key=True),
        sa.Column(
            "person", sa.String, sa.ForeignKey("people.id", ondelete="CASCADE"), nullable=False
        ),
        sa.Column("model", sa.String, nullable=False),
        sa.Column("embedding", sa.LargeBinary, nullable=False),
        sa.Column("sector", sa.Integer, nullable=False),
        *[sa.Column(k, sa.Float, nullable=False) for k in ("yaw", "pitch", "roll", "quality")],
        sa.CheckConstraint("quality BETWEEN 0 AND 1"),
        sa.CheckConstraint("sector BETWEEN -1 AND 15"),
    )
    op.create_index("ix_samples_person", "samples", ["person"])


def downgrade():
    op.drop_table("samples")
    op.drop_table("people")
