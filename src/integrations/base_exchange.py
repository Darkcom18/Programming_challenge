"""
Base exchange interface
"""
from abc import ABC, abstractmethod
from decimal import Decimal


class BaseExchange(ABC):
    """
    Abstract base class for exchange integrations

    All exchange implementations should inherit from this class
    and implement the required methods
    """

    @abstractmethod
    def get_price(self, symbol: str) -> Decimal | None:
        """
        Get current price for an instrument

        Args:
            symbol: Instrument symbol (e.g., "AAPL", "BTC")

        Returns:
            Current price or None if not available
        """
        pass

    @abstractmethod
    def get_instruments(self) -> list[dict]:
        """
        Get list of available instruments from exchange

        Returns:
            List of instrument data dictionaries
        """
        pass

    @abstractmethod
    def execute_order(
        self,
        symbol: str,
        side: str,
        quantity: Decimal,
        order_type: str,
        limit_price: Decimal | None = None
    ) -> dict:
        """
        Execute an order on the exchange

        Args:
            symbol: Instrument symbol
            side: "buy" or "sell"
            quantity: Order quantity
            order_type: "market" or "limit"
            limit_price: Limit price for limit orders

        Returns:
            Execution result dictionary
        """
        pass
