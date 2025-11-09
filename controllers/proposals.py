from datetime import datetime
from uuid import uuid4

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from auth.dependencies import get_current_user, get_db
from database.schemas import ProposalCreate, ProposalResponse, convert_proposal_to_response
from models.proposal import Proposal
from models.task import Task

router = APIRouter()


@router.post("/", response_model=ProposalResponse, status_code=status.HTTP_201_CREATED)
def create_proposal(
    payload: ProposalCreate,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    task = db.query(Task).filter(Task.id == payload.taskId).first()
    if not task:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Task not found")

    if task.user_id == current_user.id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="You cannot create a proposal for your own task",
        )

    proposal = Proposal(
        id=uuid4(),
        task_id=task.id,
        sender_id=current_user.id,
        receiver_id=task.user_id,
        cover_letter=payload.coverLetter,
        created_at=datetime.utcnow(),
    )

    db.add(proposal)
    task.has_responses = True
    db.commit()
    db.refresh(proposal)

    return convert_proposal_to_response(proposal)

