# tasks.py
from fastapi import APIRouter, Depends, HTTPException, status, Response
from sqlalchemy.orm import Session
from uuid import UUID, uuid4
from datetime import datetime
from models.task import Task
from models.proposal import Proposal
from sqlalchemy import func
from database.schemas import (
    TaskResponse,
    TaskCreate,
    convert_task_to_response,
    TaskWithProposalCountResponse,
    ProposalResponse,
    convert_proposal_to_response,
)
from auth.dependencies import get_db, get_current_user

router = APIRouter()

@router.get("/", response_model=list[TaskResponse])
def get_tasks(db: Session = Depends(get_db)):
    tasks = db.query(Task).all()
    taskslist = [convert_task_to_response(task) for task in tasks]
    tasks_sorted = sorted(taskslist, key=lambda task: task.create_date, reverse=True)
    return tasks_sorted

@router.post("/", response_model=TaskResponse)
def create_task(task: TaskCreate, db: Session = Depends(get_db), current_user=Depends(get_current_user)):
    new_task = Task(
        id=uuid4(),
        title=task.title,
        description=task.description,
        location=task.location,
        price=task.price,
        start_date=task.startDate,
        end_date=task.endDate,
        category=task.category,
        status=task.status,
        has_responses=task.hasResponses,
        is_remote=task.isRemote,
        user_id=current_user.id,
        create_date=datetime.now()
    )
    db.add(new_task)
    db.commit()
    db.refresh(new_task)
    return convert_task_to_response(new_task)

@router.get("/{task_id}", response_model=TaskResponse)
def get_task(
    task_id: UUID,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    task = db.query(Task).filter(Task.id == task_id).first()
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    proposal_exists = (
        db.query(Proposal.id)
        .filter(Proposal.task_id == task_id, Proposal.sender_id == current_user.id)
        .first()
        is not None
    )
    return convert_task_to_response(task, is_proposal_sent=proposal_exists)


@router.get("/me/", response_model=list[TaskWithProposalCountResponse])
def get_my_tasks_with_proposals(
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    tasks = (
        db.query(Task)
        .filter(Task.user_id == current_user.id)
        .order_by(Task.create_date.desc())
        .all()
    )     
    if not tasks:
        return []

    proposal_counts = dict(
        db.query(Proposal.task_id, func.count(Proposal.id))
        .filter(Proposal.task_id.in_([task.id for task in tasks]))
        .group_by(Proposal.task_id)
        .all()
    )

    return [
        TaskWithProposalCountResponse(
            **convert_task_to_response(task, is_proposal_sent=False).model_dump(),
            proposalsCount=proposal_counts.get(task.id, 0),
        )
        for task in tasks
    ]


@router.delete("/{task_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_task(task_id: UUID, db: Session = Depends(get_db), current_user=Depends(get_current_user)):
    task = db.query(Task).filter(Task.id == task_id).first()
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    if task.user_id != current_user.id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Not authorized to delete this task")
    db.delete(task)
    db.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.get("/{task_id}/proposals", response_model=list[ProposalResponse])
def get_task_proposals(
    task_id: UUID,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    task = db.query(Task).filter(Task.id == task_id).first()
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    if task.user_id != current_user.id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Not authorized to view proposals for this task")

    proposals = (
        db.query(Proposal)
        .filter(Proposal.task_id == task_id)
        .order_by(Proposal.created_at.desc())
        .all()
    )
    return [convert_proposal_to_response(proposal) for proposal in proposals]
