"""rename embedding_model to index_version"""

from alembic import op

revision = "0006"
down_revision = "0005"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.alter_column("documents", "embedding_model", new_column_name="index_version")


def downgrade() -> None:
    op.alter_column("documents", "index_version", new_column_name="embedding_model")
