# Exchange Integrations

This directory contains integrations with external exchanges for fetching instrument data and executing trades.

## Architecture

### BaseExchange

The `BaseExchange` abstract class defines the interface that all exchange integrations must implement:

- `get_price(symbol)` - Fetch current price for an instrument
- `get_instruments()` - Get list of available instruments
- `execute_order(...)` - Execute a trade order

### MockExchange

The `MockExchange` implementation provides fake data for development and testing:

- Returns mock prices with random fluctuations
- Includes sample stocks (AAPL, GOOGL, MSFT, TSLA, AMZN)
- Includes sample cryptocurrencies (BTC, ETH, BNB)
- Always succeeds for order execution

## Future Implementations

For Part 2 or production use, you can implement real exchange integrations:

### Stock Exchanges

1. **Alpha Vantage API** (Free tier available)
   ```python
   class AlphaVantageExchange(BaseExchange):
       def get_price(self, symbol):
           # Fetch from Alpha Vantage API
           pass
   ```

2. **IEX Cloud** (Free tier for basic data)

3. **Yahoo Finance** (via unofficial libraries)

### Cryptocurrency Exchanges

1. **Binance API**
   ```python
   class BinanceExchange(BaseExchange):
       def get_price(self, symbol):
           # Fetch from Binance API
           pass
   ```

2. **Coinbase Pro API**

3. **CoinGecko API** (Free, good for prices)

## Usage in Services

The exchange integrations are used by:

- `InstrumentService` - to refresh prices
- `TradingService` - to execute orders (in production)

For Part 1 (Design), the `MockExchange` is sufficient to demonstrate the architecture.
