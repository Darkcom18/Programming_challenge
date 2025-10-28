"""
Instrument schemas
"""
from decimal import Decimal
from pydantic import BaseModel

from src.constants import InstrumentType
from src.schemas.common import TimestampSchema


class InstrumentResponse(TimestampSchema):
    """Instrument response"""
    id: int
    symbol: str
    name: str
    type: InstrumentType
    description: str | None
    exchange: str | None
    current_price: Decimal | None
    is_tradable: bool


class InstrumentListParams(BaseModel):
    """Instrument list filter parameters"""
    type: InstrumentType | None = None
    search: str | None = None
    is_tradable: bool | None = True


class InstrumentPriceUpdate(BaseModel):
    """Update instrument price (admin/system only)"""
    current_price: Decimal
