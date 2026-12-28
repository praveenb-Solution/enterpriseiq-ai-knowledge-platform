"""add message sources and feedback"""

import sqlalchemy as sa
from alembic import op

revision = "0007"
down_revision = "0006"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "message_sources",
        sa.Column("message_id", sa.Uuid(), nullable=False),
        sa.Column("number", sa.Integer(), nullable=False),
        sa.Column("document_id", sa.Uuid(), nullable=False),
        sa.Column("page_number", sa.Integer(), nullable=True),
        sa.Column("content", sa.Text(), nullable=False),
        sa.ForeignKeyConstraint(
            ["document_id"],
            ["documents.id"],
            name=op.f("fk_message_sources_document_id"),
            ondelete="CASCADE",
        ),
        sa.ForeignKeyConstraint(
            ["message_id"],
            ["messages.id"],
            name=op.f("fk_message_sources_message_id"),
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint("message_id", "number", name=op.f("pk_message_sources")),
    )
    op.create_index(
        op.f("ix_message_sources_document_id"), "message_sources", ["document_id"], unique=False
    )
    op.add_column("messages", sa.Column("position", sa.Integer(), nullable=False))
    op.add_column("messages", sa.Column("answered", sa.Boolean(), nullable=True))
    op.add_column("messages", sa.Column("model", sa.String(length=100), nullable=True))
    op.add_column("messages", sa.Column("seconds", sa.Double(), nullable=True))
    op.add_column("messages", sa.Column("feedback", sa.String(length=10), nullable=True))
    op.drop_index(op.f("ix_messages_conversation_id"), table_name="messages")
    op.create_unique_constraint(
        op.f("uq_messages_conversation_id_position"), "messages", ["conversation_id", "position"]
    )
    # Alembic does not notice new check rules, so this one was added by hand.
    op.create_check_constraint(
        op.f("ck_messages_feedback"), "messages", "feedback IN ('good', 'bad')"
    )


def downgrade() -> None:
    op.drop_constraint(op.f("ck_messages_feedback"), "messages", type_="check")
    op.drop_constraint(op.f("uq_messages_conversation_id_position"), "messages", type_="unique")
    op.create_index(
        op.f("ix_messages_conversation_id"), "messages", ["conversation_id"], unique=False
    )
    op.drop_column("messages", "feedback")
    op.drop_column("messages", "seconds")
    op.drop_column("messages", "model")
    op.drop_column("messages", "answered")
    op.drop_column("messages", "position")
    op.drop_index(op.f("ix_message_sources_document_id"), table_name="message_sources")
    op.drop_table("message_sources")
