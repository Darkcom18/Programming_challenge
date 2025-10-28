"""
Mock exchange for development and demo
"""
from decimal import Decimal
from datetime import datetime
import random

from src.integrations.base_exchange import BaseExchange
from src.constants import InstrumentType


class MockExchange(BaseExchange):
    """
    Mock exchange implementation for development

    Provides fake data for testing without external API dependencies
    """

    # Mock instrument data
    MOCK_INSTRUMENTS = [
        # Stocks
        {
            "symbol": "AAPL",
            "name": "Apple Inc.",
            "type": InstrumentType.STOCK,
            "exchange": "NASDAQ",
            "base_price": Decimal("175.50"),
        },
        {
            "symbol": "GOOGL",
            "name": "Alphabet Inc.",
            "type": InstrumentType.STOCK,
            "exchange": "NASDAQ",
            "base_price": Decimal("142.30"),
        },
        {
            "symbol": "MSFT",
            "name": "Microsoft Corporation",
            "type": InstrumentType.STOCK,
            "exchange": "NASDAQ",
            "base_price": Decimal("380.75"),
        },
        {
            "symbol": "TSLA",
            "name": "Tesla, Inc.",
            "type": InstrumentType.STOCK,
            "exchange": "NASDAQ",
            "base_price": Decimal("245.60"),
        },
        {
            "symbol": "AMZN",
            "name": "Amazon.com, Inc.",
            "type": InstrumentType.STOCK,
            "exchange": "NASDAQ",
            "base_price": Decimal("178.25"),
        },
        # Cryptocurrencies
        {
            "symbol": "BTC",
            "name": "Bitcoin",
            "type": InstrumentType.CRYPTOCURRENCY,
            "exchange": "Binance",
            "base_price": Decimal("65000.00"),
        },
        {
            "symbol": "ETH",
            "name": "Ethereum",
            "type": InstrumentType.CRYPTOCURRENCY,
            "exchange": "Binance",
            "base_price": Decimal("3500.00"),
        },
        {
            "symbol": "BNB",
            "name": "Binance Coin",
            "type": InstrumentType.CRYPTOCURRENCY,
            "exchange": "Binance",
            "base_price": Decimal("320.50"),
        },
    ]

    def __init__(self):
        self.instruments_map = {inst["symbol"]: inst for inst in self.MOCK_INSTRUMENTS}

    def get_price(self, symbol: str) -> Decimal | None:
        """
        Get mock price with random fluctuation

        Simulates market price changes by adding random variation
        """
        instrument = self.instruments_map.get(symbol.upper())
        if not instrument:
            return None

        # Add random fluctuation (-2% to +2%)
        base_price = instrument["base_price"]
        fluctuation = Decimal(str(random.uniform(-0.02, 0.02)))
        current_price = base_price * (1 + fluctuation)

        return current_price.quantize(Decimal("0.01"))

    def get_instruments(self) -> list[dict]:
        """Get list of all mock instruments"""
        return self.MOCK_INSTRUMENTS.copy()

    def execute_order(
        self,
        symbol: str,
        side: str,
        quantity: Decimal,
        order_type: str,
        limit_price: Decimal | None = None
    ) -> dict:
        """
        Mock order execution

        Always succeeds and returns execution details
        """
        execution_price = self.get_price(symbol)
        if not execution_price:
            raise ValueError(f"Instrument {symbol} not found")

        return {
            "success": True,
            "order_id": f"MOCK-{datetime.now().timestamp()}",
            "symbol": symbol,
            "side": side,
            "quantity": quantity,
            "executed_price": execution_price,
            "total_amount": execution_price * quantity,
            "executed_at": datetime.now(),
        }


# Global instance
mock_exchange = MockExchange()
