"""
Bank account routes
"""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from src.core.database import get_db
from src.core.exceptions import NotFoundError, ValidationError, AuthorizationError
from src.schemas.bank_account import (
    BankAccountCreate,
    BankAccountResponse,
    DepositRequest,
    WithdrawalRequest,
)
from src.schemas.transaction import TransactionResponse
from src.services.bank_service import bank_service
from src.api.dependencies import get_current_user
from src.models.user import User


router = APIRouter(prefix="/bank-accounts", tags=["Bank Accounts"])


@router.post("", response_model=BankAccountResponse, status_code=status.HTTP_201_CREATED)
def link_bank_account(
    account_data: BankAccountCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Link a new bank account

    - **account_name**: Name on the account
    - **account_number**: Bank account number
    - **routing_number**: Bank routing number
    - **bank_name**: Name of the bank
    """
    account = bank_service.create_bank_account(db, current_user.id, account_data)
    return account


@router.get("", response_model=list[BankAccountResponse])
def list_bank_accounts(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Get all linked bank accounts for current user
    """
    accounts = bank_service.get_user_accounts(db, current_user.id)
    return accounts


@router.post("/deposit", response_model=TransactionResponse, status_code=status.HTTP_201_CREATED)
def deposit_funds(
    deposit_data: DepositRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Deposit funds from bank account to brokerage account

    - **bank_account_id**: ID of linked bank account
    - **amount**: Amount to deposit (must be > 0)
    - **description**: Optional description
    """
    try:
        transaction = bank_service.deposit(db, current_user.id, deposit_data)
        return transaction
    except (NotFoundError, AuthorizationError) as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND if isinstance(e, NotFoundError) else status.HTTP_403_FORBIDDEN,
            detail=str(e)
        )


@router.post("/withdraw", response_model=TransactionResponse, status_code=status.HTTP_201_CREATED)
def withdraw_funds(
    withdrawal_data: WithdrawalRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Withdraw funds from brokerage account to bank account

    - **bank_account_id**: ID of linked bank account
    - **amount**: Amount to withdraw (must be > 0)
    - **description**: Optional description
    """
    try:
        transaction = bank_service.withdraw(db, current_user.id, withdrawal_data)
        return transaction
    except NotFoundError as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(e)
        )
    except (AuthorizationError, ValidationError) as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
