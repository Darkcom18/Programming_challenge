"""
Portfolio schemas
"""
from decimal import Decimal
from datetime import datetime
from pydantic import BaseModel

from src.schemas.common import TimestampSchema
from src.schemas.instrument import InstrumentResponse


class PositionResponse(TimestampSchema):
    """Position response"""
    id: int
    user_id: int
    instrument_id: int
    quantity: Decimal
    average_cost: Decimal
    total_cost: Decimal
    current_value: float
    profit_loss: float
    profit_loss_percentage: float


class PositionWithInstrument(PositionResponse):
    """Position with instrument details"""
    instrument: InstrumentResponse


class PortfolioSummary(BaseModel):
    """Portfolio summary"""
    total_value: Decimal
    total_cost: Decimal
    total_profit_loss: Decimal
    total_profit_loss_percentage: float
    cash_balance: Decimal
    positions: list[PositionWithInstrument]


class PortfolioPerformance(BaseModel):
    """Historical portfolio performance"""
    date: datetime
    total_value: Decimal
    profit_loss: Decimal
    profit_loss_percentage: float


class PerformanceParams(BaseModel):
    """Performance query parameters"""
    start_date: datetime | None = None
    end_date: datetime | None = None
