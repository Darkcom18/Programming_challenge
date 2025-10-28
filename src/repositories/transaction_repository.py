"""
Transaction repository
"""
from sqlalchemy.orm import Session

from src.models.transaction import Transaction
from src.repositories.base import BaseRepository
from src.constants import TransactionType, TransactionStatus


class TransactionRepository(BaseRepository[Transaction]):
    """Repository for Transaction model"""

    def __init__(self):
        super().__init__(Transaction)

    def get_user_transactions(
        self,
        db: Session,
        user_id: int,
        transaction_type: TransactionType | None = None,
        status: TransactionStatus | None = None,
        limit: int = 100
    ) -> list[Transaction]:
        """Get transactions for a user with filters"""
        query = db.query(Transaction).filter(Transaction.user_id == user_id)

        if transaction_type:
            query = query.filter(Transaction.type == transaction_type)

        if status:
            query = query.filter(Transaction.status == status)

        return query.order_by(Transaction.created_at.desc()).limit(limit).all()

    def get_user_balance(self, db: Session, user_id: int) -> float:
        """Calculate user's cash balance from completed transactions"""
        from sqlalchemy import func

        deposits = db.query(func.sum(Transaction.amount)).filter(
            Transaction.user_id == user_id,
            Transaction.type == TransactionType.DEPOSIT,
            Transaction.status == TransactionStatus.COMPLETED
        ).scalar() or 0

        withdrawals = db.query(func.sum(Transaction.amount)).filter(
            Transaction.user_id == user_id,
            Transaction.type == TransactionType.WITHDRAWAL,
            Transaction.status == TransactionStatus.COMPLETED
        ).scalar() or 0

        buys = db.query(func.sum(Transaction.amount)).filter(
            Transaction.user_id == user_id,
            Transaction.type == TransactionType.BUY,
            Transaction.status == TransactionStatus.COMPLETED
        ).scalar() or 0

        sells = db.query(func.sum(Transaction.amount)).filter(
            Transaction.user_id == user_id,
            Transaction.type == TransactionType.SELL,
            Transaction.status == TransactionStatus.COMPLETED
        ).scalar() or 0

        return float(deposits) - float(withdrawals) - float(buys) + float(sells)


transaction_repository = TransactionRepository()
