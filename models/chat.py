from datetime import datetime
import uuid

from sqlalchemy import Column, DateTime, ForeignKey, UniqueConstraint
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship

from .base import Base


class Chat(Base):
    __tablename__ = "chats"
    __table_args__ = (
        UniqueConstraint("user_one_id", "user_two_id", name="uq_chat_participants"),
    )

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_one_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)
    user_two_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)

    user_one = relationship("User", foreign_keys=[user_one_id], back_populates="chats_initiated")
    user_two = relationship("User", foreign_keys=[user_two_id], back_populates="chats_received")
    messages = relationship("Message", back_populates="chat", cascade="all, delete-orphan")

