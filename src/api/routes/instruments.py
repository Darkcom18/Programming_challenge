"""
Instrument routes
"""
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session

from src.core.database import get_db
from src.schemas.instrument import InstrumentResponse, InstrumentListParams
from src.services.instrument_service import instrument_service
from src.constants import InstrumentType


router = APIRouter(prefix="/instruments", tags=["Instruments"])


@router.get("", response_model=list[InstrumentResponse])
def list_instruments(
    type: InstrumentType | None = Query(None, description="Filter by instrument type"),
    search: str | None = Query(None, description="Search by symbol or name"),
    is_tradable: bool = Query(True, description="Filter tradable instruments only"),
    db: Session = Depends(get_db)
):
    """
    Get list of available instruments

    - **type**: Optional filter by instrument type (stock, bond, cryptocurrency)
    - **search**: Optional search term for symbol or name
    - **is_tradable**: Filter only tradable instruments (default: true)
    """
    instruments = instrument_service.get_instruments(
        db,
        instrument_type=type,
        search=search,
        is_tradable=is_tradable
    )
    return instruments


@router.get("/{instrument_id}", response_model=InstrumentResponse)
def get_instrument(
    instrument_id: int,
    db: Session = Depends(get_db)
):
    """
    Get details of a specific instrument
    """
    instrument = instrument_service.get_instrument(db, instrument_id)
    if not instrument:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Instrument not found"
        )
    return instrument


@router.get("/symbol/{symbol}", response_model=InstrumentResponse)
def get_instrument_by_symbol(
    symbol: str,
    db: Session = Depends(get_db)
):
    """
    Get instrument by symbol (e.g., AAPL, BTC)
    """
    instrument = instrument_service.get_instrument_by_symbol(db, symbol)
    if not instrument:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Instrument with symbol '{symbol}' not found"
        )
    return instrument
