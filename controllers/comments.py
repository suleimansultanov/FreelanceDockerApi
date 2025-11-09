from uuid import uuid4

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from auth.dependencies import get_current_user, get_db
from database.schemas import CommentCreate, CommentResponse, convert_comment_to_response
from models.comment import Comment
from models.user import User

router = APIRouter()


@router.post("/", response_model=CommentResponse, status_code=status.HTTP_201_CREATED)
def create_comment(
    payload: CommentCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    if payload.userId == current_user.id:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Cannot comment on yourself")

    target_user = db.query(User).filter(User.id == payload.userId).first()
    if not target_user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")

    existing_comment = (
        db.query(Comment)
        .filter(Comment.commenter_id == current_user.id, Comment.target_user_id == payload.userId)
        .first()
    )
    if existing_comment:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="You have already commented on this user")

    content = payload.content.strip()
    if not content:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Content cannot be empty")

    comment = Comment(
        id=uuid4(),
        commenter_id=current_user.id,
        target_user_id=payload.userId,
        content=content,
    )

    db.add(comment)
    db.commit()
    db.refresh(comment)

    return convert_comment_to_response(comment)
