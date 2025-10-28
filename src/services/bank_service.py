"""
Bank account and transaction service
"""
from decimal import Decimal
from sqlalchemy.orm import Session

from src.core.exceptions import NotFoundError, ValidationError, AuthorizationError
from src.repositories.bank_account_repository import bank_account_repository
from src.repositories.transaction_repository import transaction_repository
from src.schemas.bank_account import BankAccountCreate, DepositRequest, WithdrawalRequest
from src.models.bank_account import BankAccount
from src.models.transaction import Transaction
from src.constants import TransactionType, TransactionStatus


class BankService:
    """Service for bank account operations"""

    def create_bank_account(
        self,
        db: Session,
        user_id: int,
        account_data: BankAccountCreate
    ) -> BankAccount:
        """
        Link a new bank account

        Args:
            db: Database session
            user_id: User ID
            account_data: Bank account details

        Returns:
            Created BankAccount
        """
        # Check if this is the first account (make it primary)
        existing_accounts = bank_account_repository.get_user_accounts(db, user_id)
        is_primary = len(existing_accounts) == 0

        account = bank_account_repository.create(
            db,
            user_id=user_id,
            account_name=account_data.account_name,
            account_number=account_data.account_number,
            routing_number=account_data.routing_number,
            bank_name=account_data.bank_name,
            is_primary=is_primary,
            is_verified=False,  # In production, require verification
        )

        return account

    def deposit(
        self,
        db: Session,
        user_id: int,
        deposit_data: DepositRequest
    ) -> Transaction:
        """
        Deposit funds into brokerage account

        Args:
            db: Database session
            user_id: User ID
            deposit_data: Deposit details

        Returns:
            Transaction record

        Raises:
            NotFoundError: If bank account not found
            AuthorizationError: If bank account doesn't belong to user
        """
        # Verify bank account ownership
        bank_account = bank_account_repository.get(db, deposit_data.bank_account_id)
        if not bank_account:
            raise NotFoundError("Bank account not found")

        if bank_account.user_id != user_id:
            raise AuthorizationError("Bank account does not belong to user")

        # Create transaction
        transaction = transaction_repository.create(
            db,
            user_id=user_id,
            bank_account_id=deposit_data.bank_account_id,
            type=TransactionType.DEPOSIT,
            status=TransactionStatus.COMPLETED,  # Mock: instant completion
            amount=deposit_data.amount,
            description=deposit_data.description or "Deposit from bank account",
        )

        # Update bank account balance
        bank_account.balance += deposit_data.amount
        db.commit()

        return transaction

    def withdraw(
        self,
        db: Session,
        user_id: int,
        withdrawal_data: WithdrawalRequest
    ) -> Transaction:
        """
        Withdraw funds from brokerage account

        Args:
            db: Database session
            user_id: User ID
            withdrawal_data: Withdrawal details

        Returns:
            Transaction record

        Raises:
            NotFoundError: If bank account not found
            AuthorizationError: If bank account doesn't belong to user
            ValidationError: If insufficient funds
        """
        # Verify bank account ownership
        bank_account = bank_account_repository.get(db, withdrawal_data.bank_account_id)
        if not bank_account:
            raise NotFoundError("Bank account not found")

        if bank_account.user_id != user_id:
            raise AuthorizationError("Bank account does not belong to user")

        # Check available balance
        cash_balance = transaction_repository.get_user_balance(db, user_id)
        if cash_balance < float(withdrawal_data.amount):
            raise ValidationError(f"Insufficient funds. Available: ${cash_balance:.2f}")

        # Create transaction
        transaction = transaction_repository.create(
            db,
            user_id=user_id,
            bank_account_id=withdrawal_data.bank_account_id,
            type=TransactionType.WITHDRAWAL,
            status=TransactionStatus.COMPLETED,  # Mock: instant completion
            amount=withdrawal_data.amount,
            description=withdrawal_data.description or "Withdrawal to bank account",
        )

        # Update bank account balance
        bank_account.balance -= withdrawal_data.amount
        db.commit()

        return transaction

    def get_user_accounts(self, db: Session, user_id: int) -> list[BankAccount]:
        """Get all bank accounts for a user"""
        return bank_account_repository.get_user_accounts(db, user_id)


bank_service = BankService()
