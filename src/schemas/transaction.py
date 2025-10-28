"""
Transaction schemas
"""
from decimal import Decimal
from pydantic import BaseModel

from src.constants import TransactionType, TransactionStatus
from src.schemas.common import TimestampSchema


class TransactionResponse(TimestampSchema):
    """Transaction response"""
    id: int
    user_id: int
    bank_account_id: int | None
    order_id: int | None
    type: TransactionType
    status: TransactionStatus
    amount: Decimal
    description: str | None
    reference_id: str | None


class TransactionListParams(BaseModel):
    """Transaction list filter parameters"""
    type: TransactionType | None = None
    status: TransactionStatus | None = None
    bank_account_id: int | None = None
