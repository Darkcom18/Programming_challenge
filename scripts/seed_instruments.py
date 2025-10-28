"""
Script to seed the database with mock instruments

Run with: uv run python -m scripts.seed_instruments
"""
from sqlalchemy.orm import Session

from src.core.database import SessionLocal
from src.integrations.mock_exchange import mock_exchange
from src.repositories.instrument_repository import instrument_repository


def seed_instruments():
    """Seed database with instruments from mock exchange"""
    db: Session = SessionLocal()

    try:
        instruments_data = mock_exchange.get_instruments()

        print(f"Seeding {len(instruments_data)} instruments...")

        for instrument_data in instruments_data:
            # Check if instrument already exists
            existing = instrument_repository.get_by_symbol(db, instrument_data["symbol"])

            if existing:
                print(f"  - {instrument_data['symbol']} already exists, updating price...")
                existing.current_price = mock_exchange.get_price(instrument_data["symbol"])
                db.commit()
            else:
                print(f"  + Creating {instrument_data['symbol']} - {instrument_data['name']}")
                instrument_repository.create(
                    db,
                    symbol=instrument_data["symbol"],
                    name=instrument_data["name"],
                    type=instrument_data["type"],
                    exchange=instrument_data["exchange"],
                    current_price=mock_exchange.get_price(instrument_data["symbol"]),
                    is_tradable=True,
                )

        print("\nSeeding completed successfully!")
        print(f"Total instruments: {instrument_repository.count(db)}")

    except Exception as e:
        print(f"Error seeding instruments: {e}")
        db.rollback()
    finally:
        db.close()


if __name__ == "__main__":
    seed_instruments()
