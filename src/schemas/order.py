"""
Order schemas
"""
from decimal import Decimal
from pydantic import BaseModel, Field

from src.constants import OrderType, OrderSide, OrderStatus
from src.schemas.common import TimestampSchema
from src.schemas.instrument import InstrumentResponse


class OrderCreate(BaseModel):
    """Create order request"""
    instrument_id: int
    side: OrderSide
    type: OrderType
    quantity: Decimal = Field(..., gt=0)
    limit_price: Decimal | None = Field(None, gt=0)  # Required for limit orders


class OrderResponse(TimestampSchema):
    """Order response"""
    id: int
    user_id: int
    instrument_id: int
    side: OrderSide
    type: OrderType
    status: OrderStatus
    quantity: Decimal
    limit_price: Decimal | None
    executed_price: Decimal | None
    total_amount: Decimal | None
    filled_quantity: Decimal
    exchange_order_id: str | None


class OrderWithInstrument(OrderResponse):
    """Order response with instrument details"""
    instrument: InstrumentResponse


class OrderListParams(BaseModel):
    """Order list filter parameters"""
    status: OrderStatus | None = None
    side: OrderSide | None = None
    instrument_id: int | None = None


class OrderCancel(BaseModel):
    """Cancel order request (empty body)"""
    pass
