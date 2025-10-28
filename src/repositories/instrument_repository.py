"""
Instrument repository
"""
from sqlalchemy.orm import Session

from src.models.instrument import Instrument
from src.repositories.base import BaseRepository
from src.constants import InstrumentType


class InstrumentRepository(BaseRepository[Instrument]):
    """Repository for Instrument model"""

    def __init__(self):
        super().__init__(Instrument)

    def get_by_symbol(self, db: Session, symbol: str) -> Instrument | None:
        """Get instrument by symbol"""
        return db.query(Instrument).filter(
            Instrument.symbol == symbol.upper()
        ).first()

    def get_tradable(self, db: Session, instrument_type: InstrumentType | None = None) -> list[Instrument]:
        """Get all tradable instruments, optionally filtered by type"""
        query = db.query(Instrument).filter(Instrument.is_tradable == True)

        if instrument_type:
            query = query.filter(Instrument.type == instrument_type)

        return query.all()

    def search(self, db: Session, search_term: str) -> list[Instrument]:
        """Search instruments by symbol or name"""
        search_pattern = f"%{search_term}%"
        return db.query(Instrument).filter(
            (Instrument.symbol.ilike(search_pattern)) |
            (Instrument.name.ilike(search_pattern))
        ).all()


instrument_repository = InstrumentRepository()
