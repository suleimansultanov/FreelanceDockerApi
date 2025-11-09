from datetime import datetime
from uuid import UUID, uuid4

from fastapi import APIRouter, Depends, HTTPException, status, Response
from sqlalchemy import or_
from sqlalchemy.orm import Session

from auth.dependencies import get_current_user, get_db
from database.schemas import ChatCreate, ChatResponse, convert_chat_to_response
from models.chat import Chat
from models.message import Message
from models.user import User

router = APIRouter()


@router.post("/", response_model=ChatResponse, status_code=status.HTTP_201_CREATED)
def create_chat(
    payload: ChatCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    if payload.userId == current_user.id:
        raise HTTPException(status_code=400, detail="Cannot create chat with yourself")

    other_user = db.query(User).filter(User.id == payload.userId).first()
    if not other_user:
        raise HTTPException(status_code=404, detail="User not found")

    ordered_ids = sorted([current_user.id, payload.userId], key=lambda val: str(val))
    chat = (
        db.query(Chat)
        .filter(Chat.user_one_id == ordered_ids[0], Chat.user_two_id == ordered_ids[1])
        .first()
    )

    if not chat:
        chat = Chat(
            id=uuid4(),
            user_one_id=ordered_ids[0],
            user_two_id=ordered_ids[1],
            created_at=datetime.utcnow(),
        )
        db.add(chat)
        db.flush()  # ensure chat.id is available

    message_text = payload.message.strip() if payload.message else None
    if message_text:
        new_message = Message(
            id=uuid4(),
            chat_id=chat.id,
            sender_id=current_user.id,
            receiver_id=other_user.id,
            content=message_text,
            timestamp=datetime.utcnow(),
        )
        db.add(new_message)

    db.commit()
    db.refresh(chat)

    return convert_chat_to_response(chat)


@router.get("/", response_model=list[ChatResponse])
def get_my_chats(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    chats = (
        db.query(Chat)
        .filter(
            or_(
                Chat.user_one_id == current_user.id,
                Chat.user_two_id == current_user.id,
            )
        )
        .order_by(Chat.created_at.desc())
        .all()
    )

    responses: list[ChatResponse] = []
    for chat in chats:
        last_message = (
            db.query(Message)
            .filter(Message.chat_id == chat.id)
            .order_by(Message.timestamp.desc())
            .first()
        )
        response = convert_chat_to_response(chat)
        participant_id = chat.user_two_id if chat.user_one_id == current_user.id else chat.user_one_id
        participant = db.query(User).filter(User.id == participant_id).first()
        response.participantName = participant.name if participant else None
        if last_message:
            response.lastMessage = last_message.content
            response.lastMessageAt = last_message.timestamp
            response.lastMessageSenderName = (
                last_message.chat.user_one.name
                if last_message.sender_id == chat.user_one_id
                else last_message.chat.user_two.name
            )
            response.lastMessageIsViewed = last_message.is_viewed
        responses.append(response)
    return responses


@router.post("/{chat_id}/mark-viewed", status_code=status.HTTP_204_NO_CONTENT)
def mark_chat_viewed(
    chat_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    try:
        chat_uuid = UUID(chat_id)
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid chat_id format")

    chat = db.query(Chat).filter(Chat.id == chat_uuid).first()
    if not chat:
        raise HTTPException(status_code=404, detail="Chat not found")
    if current_user.id not in (chat.user_one_id, chat.user_two_id):
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Not authorized to modify this chat")

    (
        db.query(Message)
        .filter(
            Message.chat_id == chat_uuid,
            Message.receiver_id == current_user.id,
            Message.is_viewed.is_(False),
        )
        .update({"is_viewed": True}, synchronize_session=False)
    )
    db.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)

