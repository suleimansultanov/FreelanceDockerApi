# messages.py
from datetime import datetime
from uuid import UUID, uuid4

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from auth.dependencies import get_db, get_current_user
from database.schemas import MessageCreate, MessageCreateInChat, MessageResponse
from models.chat import Chat
from models.message import Message

router = APIRouter()

def _get_or_create_chat(
    db: Session,
    user_a_id: UUID,
    user_b_id: UUID,
    create_if_missing: bool = True,
) -> Chat | None:
    ordered_ids = sorted([user_a_id, user_b_id], key=lambda val: str(val))
    chat = (
        db.query(Chat)
        .filter(Chat.user_one_id == ordered_ids[0], Chat.user_two_id == ordered_ids[1])
        .first()
    )
    if not chat and create_if_missing:
        chat = Chat(
            id=uuid4(),
            user_one_id=ordered_ids[0],
            user_two_id=ordered_ids[1],
        )
        db.add(chat)
        db.flush()
    return chat


@router.post("/send", response_model=MessageResponse)
def send_message(
    message: MessageCreate,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    try:
        receiver_id_uuid = UUID(message.receiver_id)
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid receiver_id format")
    if receiver_id_uuid == current_user.id:
        raise HTTPException(status_code=400, detail="Cannot send message to yourself")

    chat = _get_or_create_chat(db, current_user.id, receiver_id_uuid, create_if_missing=True)

    new_message = Message(
        id=uuid4(),
        sender_id=current_user.id,
        receiver_id=receiver_id_uuid,
        chat_id=chat.id if chat else None,
        content=message.content,
        timestamp=datetime.utcnow()
    )
    db.add(new_message)
    db.commit()
    db.refresh(new_message)
    return MessageResponse(
        id=str(new_message.id),
        sender_id=str(new_message.sender_id),
        receiver_id=str(new_message.receiver_id),
        content=new_message.content,
        timestamp=new_message.timestamp,
        chatId=str(new_message.chat_id) if new_message.chat_id else None,
        isViewed=new_message.is_viewed,
    )

@router.get("/{receiver_id}", response_model=list[MessageResponse])
def get_conversation(
    receiver_id: str,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    try:
        receiver_id_uuid = UUID(receiver_id)
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid receiver_id format")
    chat = _get_or_create_chat(db, current_user.id, receiver_id_uuid, create_if_missing=False)
    if not chat:
        return []

    messages = (
        db.query(Message)
        .filter(Message.chat_id == chat.id)
        .order_by(Message.timestamp)
        .all()
    )

    return [
        MessageResponse(
            id=str(msg.id),
            sender_id=str(msg.sender_id),
            receiver_id=str(msg.receiver_id),
            content=msg.content,
            timestamp=msg.timestamp,
            chatId=str(msg.chat_id) if msg.chat_id else None,
            isViewed=msg.is_viewed,
        )
        for msg in messages
    ]


@router.get("/by-chat/{chat_id}", response_model=list[MessageResponse])
def get_messages_by_chat(
    chat_id: str,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    try:
        chat_uuid = UUID(chat_id)
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid chat_id format")

    chat = db.query(Chat).filter(Chat.id == chat_uuid).first()
    if not chat:
        raise HTTPException(status_code=404, detail="Chat not found")
    if current_user.id not in (chat.user_one_id, chat.user_two_id):
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Not authorized to view this chat")

    messages = (
        db.query(Message)
        .filter(Message.chat_id == chat_uuid)
        .order_by(Message.timestamp)
        .all()
    )
    return [
        MessageResponse(
            id=str(msg.id),
            sender_id=str(msg.sender_id),
            receiver_id=str(msg.receiver_id),
            content=msg.content,
            timestamp=msg.timestamp,
            chatId=str(msg.chat_id) if msg.chat_id else None,
            isViewed=msg.is_viewed,
        )
        for msg in messages
    ]


@router.post("/by-chat/{chat_id}/send", response_model=MessageResponse)
def send_message_to_chat(
    chat_id: str,
    payload: MessageCreateInChat,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    try:
        chat_uuid = UUID(chat_id)
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid chat_id format")

    chat = db.query(Chat).filter(Chat.id == chat_uuid).first()
    if not chat:
        raise HTTPException(status_code=404, detail="Chat not found")
    if current_user.id not in (chat.user_one_id, chat.user_two_id):
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Not authorized to send messages in this chat")

    participant_ids = (chat.user_one_id, chat.user_two_id)
    receiver_id = participant_ids[1] if participant_ids[0] == current_user.id else participant_ids[0]

    message_text = payload.content.strip()
    if not message_text:
        raise HTTPException(status_code=400, detail="Message content cannot be empty")

    new_message = Message(
        id=uuid4(),
        sender_id=current_user.id,
        receiver_id=receiver_id,
        chat_id=chat.id,
        content=message_text,
        timestamp=datetime.utcnow(),
        is_viewed=False,
    )

    db.add(new_message)
    db.commit()
    db.refresh(new_message)

    return MessageResponse(
        id=str(new_message.id),
        sender_id=str(new_message.sender_id),
        receiver_id=str(new_message.receiver_id),
        content=new_message.content,
        timestamp=new_message.timestamp,
        chatId=str(new_message.chat_id),
        isViewed=new_message.is_viewed,
    )
