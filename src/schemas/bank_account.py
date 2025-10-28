"""
Bank account schemas
"""
from decimal import Decimal
from pydantic import BaseModel, Field

from src.schemas.common import TimestampSchema


class BankAccountCreate(BaseModel):
    """Create bank account request"""
    account_name: str = Field(..., min_length=1, max_length=255)
    account_number: str = Field(..., min_length=1, max_length=50)
    routing_number: str = Field(..., min_length=1, max_length=50)
    bank_name: str = Field(..., min_length=1, max_length=255)


class BankAccountResponse(TimestampSchema):
    """Bank account response"""
    id: int
    user_id: int
    account_name: str
    account_number: str  # In production, mask this
    routing_number: str  # In production, mask this
    bank_name: str
    is_verified: bool
    is_primary: bool
    balance: Decimal


class BankAccountUpdate(BaseModel):
    """Update bank account request"""
    account_name: str | None = None
    is_primary: bool | None = None


class DepositRequest(BaseModel):
    """Deposit funds request"""
    bank_account_id: int
    amount: Decimal = Field(..., gt=0)
    description: str | None = None


class WithdrawalRequest(BaseModel):
    """Withdraw funds request"""
    bank_account_id: int
    amount: Decimal = Field(..., gt=0)
    description: str | None = None
