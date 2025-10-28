"""
Bank account repository
"""
from sqlalchemy.orm import Session

from src.models.bank_account import BankAccount
from src.repositories.base import BaseRepository


class BankAccountRepository(BaseRepository[BankAccount]):
    """Repository for BankAccount model"""

    def __init__(self):
        super().__init__(BankAccount)

    def get_user_accounts(self, db: Session, user_id: int) -> list[BankAccount]:
        """Get all bank accounts for a user"""
        return db.query(BankAccount).filter(
            BankAccount.user_id == user_id
        ).all()

    def get_primary_account(self, db: Session, user_id: int) -> BankAccount | None:
        """Get primary bank account for a user"""
        return db.query(BankAccount).filter(
            BankAccount.user_id == user_id,
            BankAccount.is_primary == True
        ).first()

    def set_primary(self, db: Session, account_id: int, user_id: int) -> BankAccount | None:
        """Set an account as primary and unset others"""
        # Unset all other primary accounts
        db.query(BankAccount).filter(
            BankAccount.user_id == user_id,
            BankAccount.id != account_id
        ).update({"is_primary": False})

        # Set this account as primary
        account = self.get(db, account_id)
        if account and account.user_id == user_id:
            account.is_primary = True
            db.commit()
            db.refresh(account)
            return account
        return None


bank_account_repository = BankAccountRepository()
