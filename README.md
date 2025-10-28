# Brokerage Application

A modern brokerage platform API for investing in stocks and cryptocurrencies, built with FastAPI, PostgreSQL, and SQLAlchemy.

## Overview

This is a **Part I submission** for a backend developer programming challenge. The application demonstrates mature design thinking with a fully functional core feature set and a clear architecture for future enhancements.

### Challenge Requirements Coverage

The challenge requires implementing 5 core features:

1. **User Accounts** ✅ - Complete user registration, authentication, and profile management
2. **Bank Account Linking** ✅ - Link bank accounts, deposit/withdraw funds with transaction tracking
3. **Trading** ✅ - Buy and sell instruments (stocks, crypto) with position management
4. **Portfolio Performance** ✅ - Real-time portfolio valuation with profit/loss calculations
5. **Exchange Integration** ✅ - Mock exchange with price feeds and order execution

**All 5 core requirements are fully implemented and functional.**

### Key Features (Implemented)

- User authentication with JWT tokens (access + refresh)
- Bank account linking for deposits/withdrawals
- Trading stocks and cryptocurrencies with real-time execution
- Portfolio management and performance tracking
- Transaction history with complete audit trail
- Mock exchange integration with 8 instruments
- RESTful API with automatic OpenAPI documentation
- Idempotency support for financial operations
- Comprehensive input validation and error handling

### Additional Features (Designed for Part II)

The following features have complete database models and API schemas, but implementation is deferred to Part II live coding:

- Multi-Factor Authentication (MFA/TOTP)
- Webhook processing for external events (Stripe, Plaid, Binance)
- Audit logging middleware with anomaly detection
- Redis-based rate limiting
- Advanced idempotency with distributed locking

## Technology Stack

- **Python 3.13** - Latest Python version
- **FastAPI** - Modern, fast web framework
- **PostgreSQL 16** - Production-grade database
- **SQLAlchemy 2.0** - ORM with async support
- **Alembic** - Database migrations
- **UV** - Fast Python package manager
- **Docker** - Containerization

## Project Structure

```
src/
├── api/                    # API layer
│   ├── middleware/         # Authentication, audit logging, rate limiting
│   ├── routes/             # API endpoints
│   └── dependencies.py     # Dependency injection
├── core/                   # Core infrastructure
│   ├── config.py           # Configuration management
│   ├── database.py         # Database connection
│   ├── security.py         # JWT, password hashing
│   └── exceptions.py       # Custom exceptions
├── models/                 # SQLAlchemy ORM models
│   ├── user.py             # User model with MFA support
│   ├── instrument.py       # Tradable instruments
│   ├── bank_account.py     # Bank account linking
│   ├── transaction.py      # Financial transactions
│   ├── order.py            # Buy/sell orders
│   ├── position.py         # Portfolio positions
│   ├── audit_log.py        # Audit trail
│   ├── mfa_method.py       # MFA methods (TOTP)
│   ├── idempotency_key.py  # Idempotency tracking
│   └── external_event.py   # Webhook events
├── schemas/                # Pydantic schemas
├── services/               # Business logic layer
├── repositories/           # Database access layer
├── integrations/           # External API integrations
├── migrations/             # Alembic database migrations
├── tests/                  # Test suite
├── constants.py            # Enums and constants
└── main.py                 # FastAPI application entry point
```

## Quick Start

### Prerequisites

- Python 3.13+
- UV package manager ([installation](https://docs.astral.sh/uv/))
- Docker and Docker Compose

### Installation

1. Clone the repository
2. Copy environment variables:
   ```bash
   cp .env.example .env
   ```
3. Install dependencies:
   ```bash
   uv sync
   ```

### Running Locally

The project includes a development helper script for easy setup:

```bash
# 1. Activate the development script
source dev.sh

# 2. Start the database
start-db

# 3. Run migrations
run-migration

# 4. Start the application
start-app
```

The API will be available at http://localhost:8000

**Available commands:**
- `start-db` - Start PostgreSQL database
- `run-migration` - Run database migrations
- `start-app` - Start FastAPI application with auto-reload
- `stop-all` - Stop all services
- `reset-db` - Reset database (WARNING: deletes all data)
- `generate-migration "name"` - Generate new migration
- `help` - Show all available commands

## API Documentation

Once the server is running, visit:

- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc
- **OpenAPI JSON**: http://localhost:8000/openapi.json

## Database Migrations

```bash
# Create a new migration
uv run alembic revision --autogenerate -m "description"

# Apply migrations
uv run alembic upgrade head

# Rollback one migration
uv run alembic downgrade -1
```

## Testing

```bash
# Run all tests
uv run pytest

# Run with coverage
uv run pytest --cov=src

# Run specific test file
uv run pytest src/tests/test_auth.py
```

## API Endpoints

### Authentication (✅ Implemented)
- `POST /auth/register` - Register new user
- `POST /auth/login` - Login and get JWT tokens
- `GET /auth/me` - Get current user profile

### Bank Accounts (✅ Implemented)
- `POST /bank-accounts` - Link a bank account
- `GET /bank-accounts` - List linked accounts
- `POST /bank-accounts/deposit` - Deposit funds
- `POST /bank-accounts/withdraw` - Withdraw funds

### Instruments (✅ Implemented)
- `GET /instruments` - List tradable instruments
- `GET /instruments/{id}` - Get instrument details
- `GET /instruments/symbol/{symbol}` - Get by symbol (e.g., AAPL)

### Trading (✅ Implemented)
- `POST /orders` - Place buy/sell order
- `GET /orders` - List order history
- `GET /orders/{id}` - Get order details
- `POST /orders/{id}/cancel` - Cancel pending order

### Portfolio (✅ Implemented)
- `GET /portfolio/summary` - Portfolio summary with performance
- `GET /portfolio/positions` - List current positions
- `GET /portfolio/transactions` - Transaction history
- `GET /portfolio/balance` - Cash balance

### Multi-Factor Authentication (🔧 Part II - Models Complete)
- `POST /mfa/setup` - Setup MFA for user
- `POST /mfa/verify` - Verify MFA setup
- `POST /mfa/disable` - Disable MFA
- `GET /mfa/backup-codes` - Get backup codes

*Note: MFA endpoints return 501 Not Implemented. Database models and schemas are complete, implementation deferred to Part II.*

### Webhooks (🔧 Part II - Models Complete)
- `POST /webhooks/stripe` - Stripe webhook handler
- `POST /webhooks/plaid` - Plaid webhook handler
- `POST /webhooks/binance` - Binance webhook handler

*Note: Webhook endpoints return 501 Not Implemented. Event models complete, signature verification and handlers deferred to Part II.*

### Admin (🔧 Part II - Models Complete)
- `GET /admin/audit-logs` - View audit logs
- `GET /admin/users/{user_id}/audit-logs` - View user audit logs
- `POST /admin/audit-logs/export` - Export audit logs

*Note: Admin endpoints return 501 Not Implemented. Audit log models complete, middleware and export deferred to Part II.*

## Data Model

### Core Entities

1. **User** - Authentication, profile, and MFA settings
2. **BankAccount** - Linked bank accounts for deposits/withdrawals
3. **Instrument** - Tradable assets (stocks, bonds, crypto)
4. **Transaction** - All monetary transactions with idempotency support
5. **Order** - Buy/sell orders with status tracking
6. **Position** - Current holdings in portfolio
7. **AuditLog** - Immutable audit trail for compliance
8. **MFAMethod** - Multi-factor authentication methods (TOTP)
9. **IdempotencyKey** - Prevents duplicate financial operations
10. **ExternalEvent** - Webhook events from third-party services

See [docs/system_design.md](docs/system_design.md) for detailed DBML schema and system design.

## Architecture Highlights

### Layered Architecture

1. **API Layer** - Routes, middleware, dependencies
2. **Service Layer** - Business logic
3. **Repository Layer** - Database operations
4. **Models Layer** - Database schemas

### Design Patterns

- **Repository Pattern** - Separates data access from business logic
- **Dependency Injection** - FastAPI dependencies for DB sessions, auth
- **Schema Validation** - Pydantic for request/response validation
- **Strategy Pattern** - Exchange integrations (BaseExchange → MockExchange)

### Security Features

- **Authentication** - JWT tokens with refresh mechanism
- **Password Security** - Bcrypt hashing with salt
- **Authorization** - Protected endpoints with user context
- **Idempotency** - Header-based (`X-Idempotency-Key`) for financial operations
- **SQL Injection Protection** - SQLAlchemy ORM with parameterized queries
- **Input Validation** - Pydantic schemas with type checking
- **Error Handling** - Consistent error responses, no sensitive data leakage

## Mock Exchange

For Part I demonstration, a mock exchange is implemented with:

- **5 sample stocks**: AAPL, GOOGL, MSFT, TSLA, AMZN
- **3 sample cryptocurrencies**: BTC, ETH, BNB
- **Simulated price fluctuations**: Random walk with -2% to +2% changes
- **Instant order execution**: Orders execute immediately at current price
- **Extensible design**: BaseExchange abstract class allows easy integration with real exchanges

The mock exchange demonstrates the integration architecture without requiring API keys or external dependencies. See [src/integrations/](src/integrations/) for implementation details.

## Configuration

Environment variables are managed through `.env` file.

### Setup Configuration

1. Copy the example file:
   ```bash
   cp .env.example .env
   ```

2. Update the `.env` file with your configuration

### Required Environment Variables

**Database Configuration:**
- `DATABASE_HOST` - Database host (default: localhost)
- `DATABASE_PORT` - Database port (default: 5432)
- `DATABASE_NAME` - Database name
- `DATABASE_USER` - Database username
- `DATABASE_PASSWORD` - Database password

**Authentication Configuration:**
- `SECRET_KEY` - JWT secret key (generate secure random string)
- `ACCESS_TOKEN_EXPIRE_MINUTES` - Token expiration (default: 30)
- `REFRESH_TOKEN_EXPIRE_DAYS` - Refresh token expiration (default: 7)

**Application Configuration:**
- `DEBUG` - Enable debug mode (default: false)
- `CORS_ORIGINS` - Comma-separated allowed origins

**MFA Configuration (Optional):**
- `MFA_ISSUER` - App name for authenticator apps
- `MFA_ENCRYPTION_KEY` - 32-byte key for encrypting MFA secrets

**Webhook Configuration (Optional):**
- `STRIPE_WEBHOOK_SECRET` - Stripe webhook signing secret
- `PLAID_WEBHOOK_SECRET` - Plaid webhook secret
- `BINANCE_WEBHOOK_SECRET` - Binance webhook secret

**See `.env.example` for all available configuration options.**

⚠️ **Security Note:** Never commit `.env` file to git. It's already in `.gitignore`.

## Implementation Status Summary

### ✅ Fully Implemented (Part I)

**Core Features:**
- User authentication & authorization
- Bank account management
- Trading engine (buy/sell)
- Portfolio tracking & performance
- Transaction history
- Mock exchange integration

**Infrastructure:**
- Database models & migrations
- Repository pattern
- Service layer
- API routes & schemas
- Error handling
- Input validation
- JWT authentication
- Password security

### 🔧 Designed for Part II

**Advanced Security:**
- MFA/TOTP implementation
- Webhook signature verification
- Audit logging middleware
- Rate limiting with Redis
- Distributed idempotency locks

**Integration:**
- Real exchange APIs (Alpha Vantage, Binance, etc.)
- Stripe/Plaid webhooks
- Real-time price feeds

All Part II features have complete database schemas, Pydantic models, and API route definitions. The architecture supports seamless implementation during the live coding session.

## Documentation

- [Quick Start Guide](QUICK_START.md) - Fast setup and testing guide
- [Implementation Summary](IMPLEMENTATION_SUMMARY.md) - Detailed explanation of each requirement
- [Security Guidelines](SECURITY.md) - Security best practices and production checklist
- [System Design](docs/system_design.md) - Comprehensive design document with DBML schema
- [Project Structure](docs/structure.md) - Detailed directory structure overview
- [Requirements](docs/requirement.md) - Original challenge requirements

## Development Notes

- All financial operations use `Decimal` type for precision
- Timestamps use UTC timezone
- Database uses proper foreign keys and indexes
- Migrations are version-controlled via Alembic
- Test suite uses pytest with fixtures for database isolation

## Security

⚠️ **Important:** This project uses simple credentials for local development/testing.

**For production deployment:**
- Change all passwords and secrets in `.env`
- Generate secure JWT secret key
- Generate MFA encryption key
- Set `DEBUG=False`
- Use HTTPS/TLS
- See [SECURITY.md](SECURITY.md) for complete security guidelines
