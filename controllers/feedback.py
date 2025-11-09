from uuid import UUID, uuid4

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from auth.dependencies import get_current_user, get_db
from database.schemas import (
    FeedbackCreate,
    FeedbackResponse,
    MyFeedbackResponse,
    build_feedback_response,
    build_my_feedback_response,
)
from models.comment import Comment
from models.review import Review
from models.user import User

router = APIRouter()


@router.post("/", response_model=FeedbackResponse, status_code=status.HTTP_201_CREATED)
def leave_feedback(
    payload: FeedbackCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    if payload.userId == current_user.id:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Cannot leave feedback for yourself")

    target_user = db.query(User).filter(User.id == payload.userId).first()
    if not target_user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")

    existing_review = (
        db.query(Review)
        .filter(Review.reviewer_id == current_user.id, Review.target_user_id == payload.userId)
        .first()
    )
    if existing_review:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="You have already left a review for this user")

    existing_comment = (
        db.query(Comment)
        .filter(Comment.commenter_id == current_user.id, Comment.target_user_id == payload.userId)
        .first()
    )
    if existing_comment:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="You have already left a comment for this user")

    if payload.rating < 1 or payload.rating > 5:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Rating must be between 1 and 5")

    review = Review(
        id=uuid4(),
        reviewer_id=current_user.id,
        target_user_id=payload.userId,
        rating=payload.rating,
        content=payload.reviewContent,
    )
    db.add(review)

    comment = None
    if payload.commentContent and payload.commentContent.strip():
        comment = Comment(
            id=uuid4(),
            commenter_id=current_user.id,
            target_user_id=payload.userId,
            content=payload.commentContent.strip(),
        )
        db.add(comment)

    db.commit()
    db.refresh(review)
    if comment:
        db.refresh(comment)

    return build_feedback_response(review, comment)


@router.get("/user/{user_id}", response_model=list[FeedbackResponse])
def get_user_feedback(
    user_id: UUID,
    db: Session = Depends(get_db),
):
    target_user = db.query(User).filter(User.id == user_id).first()
    if not target_user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")

    reviews = (
        db.query(Review)
        .filter(Review.target_user_id == user_id)
        .order_by(Review.created_at.desc())
        .all()
    )
    reviewer_ids = [review.reviewer_id for review in reviews]
    comments_by_reviewer = {}
    if reviewer_ids:
        comments = (
            db.query(Comment)
            .filter(Comment.commenter_id.in_(reviewer_ids), Comment.target_user_id == user_id)
            .all()
        )
        comments_by_reviewer = {comment.commenter_id: comment for comment in comments}

    return [build_feedback_response(review, comments_by_reviewer.get(review.reviewer_id)) for review in reviews]


@router.get("/me/{user_id}", response_model=MyFeedbackResponse)
def get_my_feedback_for_user(
    user_id: UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    if current_user.id == user_id:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Cannot query feedback for yourself")

    review = (
        db.query(Review)
        .filter(Review.reviewer_id == current_user.id, Review.target_user_id == user_id)
        .first()
    )
    comment = (
        db.query(Comment)
        .filter(Comment.commenter_id == current_user.id, Comment.target_user_id == user_id)
        .first()
    )

    if not review and not comment:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Feedback not found")

    return build_my_feedback_response(review, comment, target_user_id=user_id)


@router.get("/me", response_model=list[FeedbackResponse])
def get_my_received_feedback(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    reviews = (
        db.query(Review)
        .filter(Review.target_user_id == current_user.id)
        .order_by(Review.created_at.desc())
        .all()
    )
    reviewer_ids = [review.reviewer_id for review in reviews]
    comments_by_reviewer = {}
    if reviewer_ids:
        comments = (
            db.query(Comment)
            .filter(Comment.commenter_id.in_(reviewer_ids), Comment.target_user_id == current_user.id)
            .all()
        )
        comments_by_reviewer = {comment.commenter_id: comment for comment in comments}

    return [build_feedback_response(review, comments_by_reviewer.get(review.reviewer_id)) for review in reviews]
