from pydantic import BaseModel
from typing import Optional
from uuid import UUID
from datetime import datetime
from enum import Enum
from datetime import date
from models.user import User
from models.user_info import UserInfo
from models.contract import Contract
from models.review import Review
from models.comment import Comment


class TaskStatus(str, Enum):
    OPEN = "open"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"

class TaskCategory(str, Enum):
    CLEANING = "cleaning"
    DELIVERY = "delivery"
    writing = "writing"
    design = "design"
    education = "education" 
    other = "other"


class CategoryEnum(str, Enum):
    CLEANING = "cleaning"
    DELIVERY = "delivery"
    writing = "writing"
    design = "design"
    education = "education" 
    other = "other"

class StatusEnum(str, Enum):
    open = "open"
    in_progress = "in_progress"
    completed = "completed"

class TaskCreate(BaseModel):
    title: str
    description: str
    location: Optional[str]
    price: float
    startDate: date
    endDate: Optional[date]
    category: TaskCategory
    status: TaskStatus
    hasResponses: bool
    isRemote: bool

class TaskResponse(BaseModel):
    id: UUID
    title: str
    startDate: Optional[date] = None
    endDate: Optional[date] = None
    category: CategoryEnum
    status: StatusEnum
    hasResponses: bool
    isRemote: bool
    price: float
    create_date: datetime
    description: str
    location: Optional[str] = None
    authorName: Optional[str] = None
    isProposalSent: bool = False

class TokenData(BaseModel):
    username: str | None = None

def convert_task_to_response(task_db_model, is_proposal_sent: bool | None = None) -> TaskResponse:
    if is_proposal_sent is None:
        is_proposal_sent = False
    return TaskResponse(
        id=task_db_model.id,
        title=task_db_model.title,
        startDate=task_db_model.start_date,
        endDate=task_db_model.end_date,
        category=task_db_model.category.lower(),  # convert to lowercase
        status=task_db_model.status.lower(),
        hasResponses=task_db_model.has_responses,
        isRemote=task_db_model.is_remote,
        price=task_db_model.price,
        create_date=task_db_model.create_date,
        location=task_db_model.location,
        description=task_db_model.description,
        authorName=getattr(task_db_model.user, "name", None),
        isProposalSent=is_proposal_sent
        
    )


class MessageCreate(BaseModel):
    receiver_id: str
    content: str


class MessageCreateInChat(BaseModel):
    content: str


class MessageResponse(BaseModel):
    id: str
    sender_id: str
    receiver_id: str
    content: str
    timestamp: datetime
    chatId: Optional[str] = None
    isViewed: bool = False

    class Config:
        from_attributes = True

class UserResponse(BaseModel):
    id: UUID
    name: str

    class Config:
        from_attributes = True

def convert_user_to_response(user: User) -> UserResponse:
    return UserResponse.from_orm(user)


def convert_user_info_to_detail_response(info: UserInfo) -> UserInfoDetailResponse:
    return UserInfoDetailResponse(
        phone=info.phone,
        firstName=info.first_name,
        lastName=info.last_name,
        middleName=info.middle_name,
        email=info.email,
        address=info.address,
        gender=info.gender,
        age=info.age,
        country=info.country,
    )


class ProposalCreate(BaseModel):
    taskId: UUID
    coverLetter: str


class ProposalResponse(BaseModel):
    id: UUID
    taskId: UUID
    senderId: UUID
    senderName: Optional[str] = None
    coverLetter: str
    createdAt: datetime
    isContractOffered: bool

    class Config:
        from_attributes = True


def convert_proposal_to_response(proposal_db_model) -> ProposalResponse:
    return ProposalResponse(
        id=proposal_db_model.id,
        taskId=proposal_db_model.task_id,
        senderId=proposal_db_model.sender_id,
        senderName=getattr(proposal_db_model.sender, "name", None),
        coverLetter=proposal_db_model.cover_letter,
        createdAt=proposal_db_model.created_at,
        isContractOffered=proposal_db_model.is_contract_offered,
    )


class TaskWithProposalCountResponse(TaskResponse):
    proposalsCount: int = 0


class UserInfoResponse(BaseModel):
    name: str
    tasksCompleted: int
    rating: Optional[float] = None


class UserInfoRequest(BaseModel):
    phone: Optional[str] = None
    firstName: Optional[str] = None
    lastName: Optional[str] = None
    middleName: Optional[str] = None
    email: Optional[str] = None
    address: Optional[str] = None
    gender: Optional[str] = None
    age: Optional[int] = None
    country: Optional[str] = None


class UserInfoDetailResponse(BaseModel):
    phone: Optional[str] = None
    firstName: Optional[str] = None
    lastName: Optional[str] = None
    middleName: Optional[str] = None
    email: Optional[str] = None
    address: Optional[str] = None
    gender: Optional[str] = None
    age: Optional[int] = None
    country: Optional[str] = None


class ContractCreate(BaseModel):
    taskId: UUID
    freelancerId: UUID
    hirerId: UUID
    amount: float
    isContractAccepted: Optional[bool] = None


class ContractResponse(BaseModel):
    id: UUID
    taskId: UUID
    freelancerId: UUID
    hirerId: UUID
    amount: float
    isContractAccepted: bool
    freelancerName: Optional[str] = None
    hirerName: Optional[str] = None


class ReviewCreate(BaseModel):
    userId: UUID
    rating: int
    content: Optional[str] = None


class ReviewResponse(BaseModel):
    id: UUID
    reviewerId: UUID
    reviewerName: Optional[str] = None
    userId: UUID
    rating: int
    content: Optional[str] = None
    createdAt: datetime

    class Config:
        from_attributes = True


class CommentCreate(BaseModel):
    userId: UUID
    content: str


class CommentResponse(BaseModel):
    id: UUID
    commenterId: UUID
    commenterName: Optional[str] = None
    userId: UUID
    content: str
    createdAt: datetime

    class Config:
        from_attributes = True


class FeedbackCreate(BaseModel):
    userId: UUID
    rating: int
    reviewContent: Optional[str] = None
    commentContent: Optional[str] = None


class FeedbackResponse(BaseModel):
    reviewId: UUID
    reviewerId: UUID
    reviewerName: Optional[str] = None
    userId: UUID
    rating: int
    reviewContent: Optional[str] = None
    reviewCreatedAt: datetime
    commentId: Optional[UUID] = None
    commentContent: Optional[str] = None
    commentCreatedAt: Optional[datetime] = None


class MyFeedbackResponse(BaseModel):
    userId: UUID
    reviewId: Optional[UUID] = None
    rating: Optional[int] = None
    reviewContent: Optional[str] = None
    reviewCreatedAt: Optional[datetime] = None
    commentId: Optional[UUID] = None
    commentContent: Optional[str] = None
    commentCreatedAt: Optional[datetime] = None


def convert_contract_to_response(contract: Contract) -> ContractResponse:
    return ContractResponse(
        id=contract.id,
        taskId=contract.task_id,
        freelancerId=contract.freelancer_id,
        hirerId=contract.hirer_id,
        amount=float(contract.amount),
        isContractAccepted=contract.is_contract_accepted,
        freelancerName=getattr(contract.freelancer, "name", None),
        hirerName=getattr(contract.hirer, "name", None),
    )


def convert_review_to_response(review: Review) -> ReviewResponse:
    return ReviewResponse(
        id=review.id,
        reviewerId=review.reviewer_id,
        reviewerName=getattr(review.reviewer, "name", None),
        userId=review.target_user_id,
        rating=review.rating,
        content=review.content,
        createdAt=review.created_at,
    )


def convert_comment_to_response(comment: Comment) -> CommentResponse:
    return CommentResponse(
        id=comment.id,
        commenterId=comment.commenter_id,
        commenterName=getattr(comment.commenter, "name", None),
        userId=comment.target_user_id,
        content=comment.content,
        createdAt=comment.created_at,
    )


def build_feedback_response(review: Review, comment: Optional[Comment]) -> FeedbackResponse:
    return FeedbackResponse(
        reviewId=review.id,
        reviewerId=review.reviewer_id,
        reviewerName=getattr(review.reviewer, "name", None),
        userId=review.target_user_id,
        rating=review.rating,
        reviewContent=review.content,
        reviewCreatedAt=review.created_at,
        commentId=comment.id if comment else None,
        commentContent=comment.content if comment else None,
        commentCreatedAt=comment.created_at if comment else None,
    )


def build_my_feedback_response(review: Optional[Review], comment: Optional[Comment], target_user_id: UUID) -> MyFeedbackResponse:
    return MyFeedbackResponse(
        userId=target_user_id,
        reviewId=review.id if review else None,
        rating=review.rating if review else None,
        reviewContent=review.content if review else None,
        reviewCreatedAt=review.created_at if review else None,
        commentId=comment.id if comment else None,
        commentContent=comment.content if comment else None,
        commentCreatedAt=comment.created_at if comment else None,
    )


class ChatCreate(BaseModel):
    userId: UUID
    message: Optional[str] = None


class ChatResponse(BaseModel):
    id: UUID
    userOneId: UUID
    userTwoId: UUID
    createdAt: datetime
    lastMessage: Optional[str] = None
    lastMessageAt: Optional[datetime] = None
    lastMessageSenderName: Optional[str] = None
    lastMessageIsViewed: Optional[bool] = None
    participantName: Optional[str] = None

    class Config:
        from_attributes = True


def convert_chat_to_response(chat) -> ChatResponse:
    return ChatResponse(
        id=chat.id,
        userOneId=chat.user_one_id,
        userTwoId=chat.user_two_id,
        createdAt=chat.created_at,
    )