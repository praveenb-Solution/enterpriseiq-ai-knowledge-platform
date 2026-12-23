"""add embedding model"""

import sqlalchemy as sa
from alembic import op

revision = "0005"
down_revision = "0004"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column("documents", sa.Column("embedding_model", sa.String(length=200), nullable=True))


def downgrade() -> None:
    op.drop_column("documents", "embedding_model")
