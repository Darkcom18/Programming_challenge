"""
Instrument service for managing tradable assets
"""
from sqlalchemy.orm import Session

from src.repositories.instrument_repository import instrument_repository
from src.models.instrument import Instrument
from src.constants import InstrumentType


class InstrumentService:
    """Service for instrument operations"""

    def get_instruments(
        self,
        db: Session,
        instrument_type: InstrumentType | None = None,
        search: str | None = None,
        is_tradable: bool = True
    ) -> list[Instrument]:
        """
        Get instruments with filters

        Args:
            db: Database session
            instrument_type: Filter by instrument type
            search: Search by symbol or name
            is_tradable: Filter by tradable status

        Returns:
            List of instruments
        """
        if search:
            instruments = instrument_repository.search(db, search)
            if instrument_type:
                instruments = [i for i in instruments if i.type == instrument_type]
            if is_tradable:
                instruments = [i for i in instruments if i.is_tradable]
            return instruments

        if is_tradable:
            return instrument_repository.get_tradable(db, instrument_type)

        return instrument_repository.get_multi(db, type=instrument_type)

    def get_instrument(self, db: Session, instrument_id: int) -> Instrument | None:
        """Get instrument by ID"""
        return instrument_repository.get(db, instrument_id)

    def get_instrument_by_symbol(self, db: Session, symbol: str) -> Instrument | None:
        """Get instrument by symbol"""
        return instrument_repository.get_by_symbol(db, symbol)

    def refresh_prices(self, db: Session) -> None:
        """
        Refresh instrument prices from exchange

        This is a placeholder for integration with real exchange APIs
        In production, this would fetch current prices from exchanges
        """
        # TODO: Implement exchange integration
        # For now, this is a no-op
        # In Part 2, we can implement actual price fetching
        pass


instrument_service = InstrumentService()
