from uuid import uuid4

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from auth.dependencies import get_current_user, get_db
from database.schemas import ReviewCreate, ReviewResponse, convert_review_to_response
from models.review import Review
from models.user import User

router = APIRouter()


@router.post("/", response_model=ReviewResponse, status_code=status.HTTP_201_CREATED)
def create_review(
    payload: ReviewCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    if payload.userId == current_user.id:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Cannot review yourself")

    target_user = db.query(User).filter(User.id == payload.userId).first()
    if not target_user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")

    existing_review = (
        db.query(Review)
        .filter(Review.reviewer_id == current_user.id, Review.target_user_id == payload.userId)
        .first()
    )
    if existing_review:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="You have already reviewed this user")

    if payload.rating < 1 or payload.rating > 5:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Rating must be between 1 and 5")

    review = Review(
        id=uuid4(),
        reviewer_id=current_user.id,
        target_user_id=payload.userId,
        rating=payload.rating,
        content=payload.content,
    )

    db.add(review)
    db.commit()
    db.refresh(review)

    return convert_review_to_response(review)
