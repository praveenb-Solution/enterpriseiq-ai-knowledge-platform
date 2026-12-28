"""Rules for saved conversations. Only the person who started one can open it, not even admins."""

import uuid

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.core.errors import Problem
from app.models import Conversation, Document, Membership, Message, MessageSource
from app.rag.llm import LanguageModel
from app.security.documents import can_read
from app.services.answers import answer_question


def list_mine(db: Session, membership: Membership) -> list[Conversation]:
    return db.scalars(
        select(Conversation)
        .where(
            Conversation.organization_id == membership.organization_id,
            Conversation.user_id == membership.user_id,
        )
        .order_by(Conversation.created_at.desc(), Conversation.id)
        .limit(100)
    ).all()


def get_mine(
    db: Session, membership: Membership, conversation_id: uuid.UUID, lock: bool = False
) -> Conversation:
    query = select(Conversation).where(
        Conversation.id == conversation_id,
        Conversation.organization_id == membership.organization_id,
        Conversation.user_id == membership.user_id,
    )
    conversation = db.scalar(query.with_for_update() if lock else query)
    if conversation is None:
        raise Problem(404, "Conversation not found.")
    return conversation


def messages_of(
    db: Session, membership: Membership, conversation: Conversation
) -> list[tuple[Message, list[tuple[MessageSource, str]]]]:
    """Each message with its sources. Sources the person may no longer read are left out."""
    messages = db.scalars(
        select(Message).where(Message.conversation_id == conversation.id).order_by(Message.position)
    ).all()
    sources: dict[uuid.UUID, list[tuple[MessageSource, str]]] = {m.id: [] for m in messages}
    rows = db.execute(
        select(MessageSource, Document.filename)
        .join(Document, Document.id == MessageSource.document_id)
        .where(MessageSource.message_id.in_(sources), can_read(membership))
        .order_by(MessageSource.number)
    )
    for source, filename in rows:
        sources[source.message_id].append((source, filename))
    return [(message, sources[message.id]) for message in messages]


def ask(
    db: Session,
    membership: Membership,
    question: str,
    model: LanguageModel,
    conversation_id: uuid.UUID | None = None,
) -> Conversation:
    """Answers a question and saves both messages. If the model fails, nothing is saved."""
    if conversation_id:
        get_mine(db, membership, conversation_id)
    member = (membership.organization_id, membership.user_id)
    result = answer_question(db, membership, question, model)

    # Writing took seconds. Check again that the person may still see what was used.
    membership = db.get(Membership, member, populate_existing=True)
    if membership is None:
        raise Problem(404, "Organization not found.")
    used = {source.document_id for source in result.answer.sources}
    readable = db.scalars(
        select(Document.id)
        .where(Document.id.in_(used), can_read(membership))
        .with_for_update(key_share=True)
    ).all()
    if used != set(readable):
        raise Problem(409, "A document changed while the answer was written. Please ask again.")

    if conversation_id:
        conversation = get_mine(db, membership, conversation_id, lock=True)
    else:
        title = question if len(question) <= 80 else question[:79].rstrip() + "…"
        conversation = Conversation(organization_id=member[0], user_id=member[1], title=title)
        db.add(conversation)
        db.flush()
    last = db.scalar(
        select(func.max(Message.position)).where(Message.conversation_id == conversation.id)
    )
    position = (last or 0) + 1
    reply = Message(
        id=uuid.uuid4(),
        conversation_id=conversation.id,
        position=position + 1,
        role="assistant",
        content=result.text,
        answered=result.answer.text is not None,
        model=model.name,
        seconds=result.search_seconds + result.answer_seconds,
    )
    db.add_all(
        [
            Message(
                conversation_id=conversation.id, position=position, role="user", content=question
            ),
            reply,
        ]
    )
    db.flush()
    db.add_all(
        MessageSource(
            message_id=reply.id,
            number=number,
            document_id=source.document_id,
            page_number=source.page_number,
            content=source.content,
        )
        for number, source in enumerate(result.answer.sources, 1)
    )
    db.commit()
    return conversation


def give_feedback(
    db: Session, conversation: Conversation, message_id: uuid.UUID, feedback: str | None
) -> None:
    message = db.scalar(
        select(Message).where(
            Message.id == message_id,
            Message.conversation_id == conversation.id,
            Message.role == "assistant",
        )
    )
    if message is None:
        raise Problem(404, "Answer not found.")
    message.feedback = feedback
    db.commit()


def remove(db: Session, conversation: Conversation) -> None:
    db.delete(conversation)
    db.commit()
