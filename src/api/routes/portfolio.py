"""
Portfolio routes
"""
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from src.core.database import get_db
from src.schemas.portfolio import PortfolioSummary, PositionWithInstrument
from src.schemas.transaction import TransactionResponse
from src.services.portfolio_service import portfolio_service
from src.repositories.transaction_repository import transaction_repository
from src.api.dependencies import get_current_user
from src.models.user import User


router = APIRouter(prefix="/portfolio", tags=["Portfolio"])


@router.get("/summary", response_model=PortfolioSummary)
def get_portfolio_summary(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Get complete portfolio summary

    Returns:
    - Total portfolio value
    - Total cost basis
    - Profit/loss (unrealized)
    - Cash balance
    - All current positions with details
    """
    summary = portfolio_service.get_portfolio_summary(db, current_user.id)
    return summary


@router.get("/positions", response_model=list[PositionWithInstrument])
def get_positions(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Get all current positions

    Returns list of positions with instrument details and performance metrics
    """
    positions = portfolio_service.get_positions(db, current_user.id)

    # Convert to response schema
    from src.schemas.portfolio import PositionWithInstrument
    return [
        PositionWithInstrument(
            id=p.id,
            user_id=p.user_id,
            instrument_id=p.instrument_id,
            quantity=p.quantity,
            average_cost=p.average_cost,
            total_cost=p.total_cost,
            current_value=p.current_value,
            profit_loss=p.profit_loss,
            profit_loss_percentage=p.profit_loss_percentage,
            created_at=p.created_at,
            updated_at=p.updated_at,
            instrument=p.instrument,
        )
        for p in positions
    ]


@router.get("/transactions", response_model=list[TransactionResponse])
def get_transactions(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Get transaction history

    Returns all transactions (deposits, withdrawals, trades)
    """
    transactions = transaction_repository.get_user_transactions(
        db,
        current_user.id
    )
    return transactions


@router.get("/balance")
def get_cash_balance(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Get current cash balance

    Returns available cash for trading
    """
    balance = transaction_repository.get_user_balance(db, current_user.id)
    return {
        "user_id": current_user.id,
        "cash_balance": balance,
        "currency": "USD"
    }
