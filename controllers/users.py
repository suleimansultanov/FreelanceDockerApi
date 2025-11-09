# users.py
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import select
from uuid import UUID
from models.user import User
from models.user_info import UserInfo
from database.schemas import (
    UserResponse,
    convert_user_to_response,
    UserInfoResponse,
    UserInfoRequest,
    UserInfoDetailResponse,
    convert_user_info_to_detail_response,
)
from auth.dependencies import get_db, get_current_user

router = APIRouter()

@router.get("/search", response_model=list[UserResponse])
def search_users(q: str, db: Session = Depends(get_db)):
    result = db.execute(select(User).filter(User.name.contains(q)).limit(20))
    users = result.scalars().all()
    return [convert_user_to_response(user) for user in users]


@router.get("/info", response_model=UserInfoResponse)
def get_user_info(userId: UUID, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.id == userId).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return UserInfoResponse(
        name=user.name,
        tasksCompleted=user.tasks_completed,
        rating=user.rating,
    )


@router.post("/info", response_model=UserInfoDetailResponse)
def save_user_info(
    payload: UserInfoRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    user_info = db.query(UserInfo).filter(UserInfo.user_id == current_user.id).first()
    if not user_info:
        user_info = UserInfo(user_id=current_user.id)
        db.add(user_info)

    data = payload.dict(exclude_unset=True, exclude_none=True)
    field_map = {
        "phone": "phone",
        "firstName": "first_name",
        "lastName": "last_name",
        "middleName": "middle_name",
        "email": "email",
        "address": "address",
        "gender": "gender",
        "age": "age",
        "country": "country",
    }

    for key, value in data.items():
        setattr(user_info, field_map[key], value)

    db.commit()
    db.refresh(user_info)

    return convert_user_info_to_detail_response(user_info)


@router.get("/info/me", response_model=UserInfoDetailResponse)
def get_my_user_info(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    user_info = db.query(UserInfo).filter(UserInfo.user_id == current_user.id).first()
    if not user_info:
        return UserInfoDetailResponse()
    return convert_user_info_to_detail_response(user_info)
