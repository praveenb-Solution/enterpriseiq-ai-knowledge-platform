import uuid
from typing import Annotated

from fastapi import APIRouter, Depends

from app.core.database import Database
from app.models import Conversation
from app.rag.llm import ChatModel
from app.schemas.answers import AskRequest
from app.schemas.conversations import (
    ConversationResponse,
    ConversationSummary,
    FeedbackRequest,
    MessageResponse,
    MessageSourceResponse,
)
from app.security.limits import count_question
from app.security.roles import OrganizationMember
from app.services import conversations

router = APIRouter(prefix="/organizations/{organization_id}/conversations", tags=["conversations"])


def get_mine(
    conversation_id: uuid.UUID, membership: OrganizationMember, db: Database
) -> Conversation:
    return conversations.get_mine(db, membership, conversation_id)


MyConversation = Annotated[Conversation, Depends(get_mine)]


def show(db: Database, membership: OrganizationMember, conversation: Conversation):
    messages = [
        MessageResponse(
            id=message.id,
            role=message.role,
            content=message.content,
            created_at=message.created_at,
            answered=message.answered,
            seconds=message.seconds,
            feedback=message.feedback,
            sources=[
                MessageSourceResponse(
                    number=source.number,
                    document_id=source.document_id,
                    filename=filename,
                    page_number=source.page_number,
                    content=source.content,
                )
                for source, filename in sources
            ],
        )
        for message, sources in conversations.messages_of(db, membership, conversation)
    ]
    summary = ConversationSummary.model_validate(conversation).model_dump()
    return ConversationResponse(**summary, messages=messages)


@router.get("")
def list_conversations(membership: OrganizationMember, db: Database) -> list[ConversationSummary]:
    return conversations.list_mine(db, membership)


@router.post("", status_code=201, dependencies=[Depends(count_question)])
def start(
    data: AskRequest, membership: OrganizationMember, db: Database, model: ChatModel
) -> ConversationResponse:
    return show(db, membership, conversations.ask(db, membership, data.question, model))


@router.get("/{conversation_id}")
def open_conversation(
    conversation: MyConversation, membership: OrganizationMember, db: Database
) -> ConversationResponse:
    return show(db, membership, conversation)


@router.post("/{conversation_id}/messages", status_code=201, dependencies=[Depends(count_question)])
def ask_more(
    conversation_id: uuid.UUID,
    data: AskRequest,
    membership: OrganizationMember,
    db: Database,
    model: ChatModel,
) -> ConversationResponse:
    conversation = conversations.ask(db, membership, data.question, model, conversation_id)
    return show(db, membership, conversation)


@router.put("/{conversation_id}/messages/{message_id}/feedback", status_code=204)
def give_feedback(
    message_id: uuid.UUID, data: FeedbackRequest, conversation: MyConversation, db: Database
):
    conversations.give_feedback(db, conversation, message_id, data.feedback)


@router.delete("/{conversation_id}", status_code=204)
def delete_conversation(conversation: MyConversation, db: Database):
    conversations.remove(db, conversation)
