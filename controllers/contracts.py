from uuid import uuid4, UUID

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from auth.dependencies import get_current_user, get_db
from database.schemas import ContractCreate, ContractResponse, convert_contract_to_response
from models.contract import Contract
from models.proposal import Proposal
from models.task import Task
from models.user import User

router = APIRouter()


@router.post("/", response_model=ContractResponse, status_code=status.HTTP_201_CREATED)
def create_contract(
    payload: ContractCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    if current_user.id != payload.hirerId:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Only the hirer can create a contract")

    task = db.query(Task).filter(Task.id == payload.taskId).first()
    if not task:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Task not found")

    freelancer = db.query(User).filter(User.id == payload.freelancerId).first()
    if not freelancer:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Freelancer not found")

    hirer = db.query(User).filter(User.id == payload.hirerId).first()
    if not hirer:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Hirer not found")

    if task.user_id != payload.hirerId:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Hirer must be the task owner")

    existing_contract = (
        db.query(Contract)
        .filter(Contract.task_id == payload.taskId, Contract.freelancer_id == payload.freelancerId)
        .first()
    )
    if existing_contract:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Contract already exists for this freelancer and task")

    contract = Contract(
        id=uuid4(),
        task_id=payload.taskId,
        freelancer_id=payload.freelancerId,
        hirer_id=payload.hirerId,
        amount=payload.amount,
        is_contract_accepted=payload.isContractAccepted if payload.isContractAccepted is not None else False,
    )

    db.add(contract)

    proposal = (
        db.query(Proposal)
        .filter(Proposal.task_id == payload.taskId, Proposal.sender_id == payload.freelancerId)
        .first()
    )
    if proposal:
        proposal.is_contract_offered = True

    db.commit()
    db.refresh(contract)

    return convert_contract_to_response(contract)


@router.get("/me", response_model=list[ContractResponse])
def get_my_contracts(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    contracts = (
        db.query(Contract)
        .filter(
            (Contract.hirer_id == current_user.id)
            | (Contract.freelancer_id == current_user.id)
        )
        .order_by(Contract.created_at.desc())
        .all()
    )
    return [convert_contract_to_response(contract) for contract in contracts]


@router.get("/{contract_id}", response_model=ContractResponse)
def get_contract_details(
    contract_id: UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    contract = db.query(Contract).filter(Contract.id == contract_id).first()
    if not contract:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Contract not found")
    if current_user.id not in (contract.hirer_id, contract.freelancer_id):
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Not authorized to view this contract")
    return convert_contract_to_response(contract)


@router.post("/{contract_id}/accept", response_model=ContractResponse)
def accept_contract(
    contract_id: UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    contract = db.query(Contract).filter(Contract.id == contract_id).first()
    if not contract:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Contract not found")
    if contract.freelancer_id != current_user.id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Only the freelancer can accept the contract")
    if contract.is_contract_accepted:
        return convert_contract_to_response(contract)

    contract.is_contract_accepted = True
    db.commit()
    db.refresh(contract)
    return convert_contract_to_response(contract)
