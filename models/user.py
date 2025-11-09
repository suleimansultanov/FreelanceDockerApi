# models.py
from sqlalchemy import create_engine, Column, String, Integer, Boolean, Float
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import declarative_base
from sqlalchemy.orm import relationship
import uuid
from .base import Base

class User(Base):
    __tablename__ = "users"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name = Column(String, unique=True, index=True, nullable=False)
    hashed_password = Column(String, nullable=False)
    avatar_url = Column(String, nullable=True)
    balance = Column(Float, default=0.0)
    tasks_created = Column(Integer, default=0)
    tasks_completed = Column(Integer, default=0)
    is_verified = Column(Boolean, default=False)
    rating = Column(Float, nullable=True)

    tasks = relationship("Task", back_populates="user")  # обратная связь
    proposals_sent = relationship(
        "Proposal",
        back_populates="sender",
        foreign_keys="Proposal.sender_id",
    )
    proposals_received = relationship(
        "Proposal",
        back_populates="receiver",
        foreign_keys="Proposal.receiver_id",
    )
    chats_initiated = relationship(
        "Chat",
        back_populates="user_one",
        foreign_keys="Chat.user_one_id",
    )
    chats_received = relationship(
        "Chat",
        back_populates="user_two",
        foreign_keys="Chat.user_two_id",
    )
    info = relationship(
        "UserInfo",
        back_populates="user",
        uselist=False,
        cascade="all, delete-orphan",
    )
    contracts_as_freelancer = relationship(
        "Contract",
        back_populates="freelancer",
        foreign_keys="Contract.freelancer_id",
    )
    contracts_as_hirer = relationship(
        "Contract",
        back_populates="hirer",
        foreign_keys="Contract.hirer_id",
    )
    reviews_given = relationship(
        "Review",
        back_populates="reviewer",
        foreign_keys="Review.reviewer_id",
        cascade="all, delete-orphan",
    )
    reviews_received = relationship(
        "Review",
        back_populates="target_user",
        foreign_keys="Review.target_user_id",
        cascade="all, delete-orphan",
    )
    comments_given = relationship(
        "Comment",
        back_populates="commenter",
        foreign_keys="Comment.commenter_id",
        cascade="all, delete-orphan",
    )
    comments_received = relationship(
        "Comment",
        back_populates="target_user",
        foreign_keys="Comment.target_user_id",
        cascade="all, delete-orphan",
    )
