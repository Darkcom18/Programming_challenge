"""
FastAPI application entry point
"""
import logging
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from src.api.middleware.error_handler import ErrorHandlerMiddleware
from src.api.middleware.logging import LoggingMiddleware
from src.api.routes import admin, auth, bank_accounts, instruments, mfa, portfolio, trading, webhooks
from src.core.config import settings
from src.core.database import Base, engine

# Configure logging
logging.basicConfig(
    level=logging.INFO if settings.DEBUG else logging.WARNING,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

logger = logging.getLogger(__name__)

# Create FastAPI app
app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description="""
    Brokerage API for investing in stocks and cryptocurrencies

    ## Features

    * **User Authentication** - Register and login with JWT tokens
    * **Bank Account Linking** - Link bank accounts for deposits/withdrawals
    * **Instrument Trading** - Buy and sell stocks and cryptocurrencies
    * **Portfolio Management** - View positions and performance
    * **Transaction History** - Track all financial transactions
    * **Multi-Factor Authentication** - TOTP-based MFA for enhanced security ✅ IMPLEMENTED
    * **Audit Logging** - Comprehensive audit trail for compliance (Designed - Models Complete)
    * **Webhook Integration** - Receive events from external providers (Designed - Models Complete)

    ## Authentication

    Most endpoints require authentication via Bearer token:
    1. Register a new user at `/auth/register`
    2. Login at `/auth/login` to get access token
    3. Include token in Authorization header: `Bearer <token>`
    """,
    docs_url="/docs",
    redoc_url="/redoc",
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Add custom middleware
app.add_middleware(LoggingMiddleware)
app.add_middleware(ErrorHandlerMiddleware)

# Include routers
# Core routers (Fully Implemented)
app.include_router(auth.router)
app.include_router(bank_accounts.router)
app.include_router(instruments.router)
app.include_router(trading.router)
app.include_router(portfolio.router)

# Additional routers (Enhanced Features)
app.include_router(mfa.router)  # ✅ FULLY IMPLEMENTED - TOTP MFA with backup codes
app.include_router(webhooks.router)  # Models complete, returns 501
app.include_router(admin.router)  # Models complete, returns 501


@app.on_event("startup")
async def startup_event():
    """
    Startup event handler

    Initialize database and perform other startup tasks
    """
    logger.info(f"Starting {settings.APP_NAME} v{settings.APP_VERSION}")
    logger.info(f"Debug mode: {settings.DEBUG}")

    # Create tables (for development only - use Alembic in production)
    if settings.DEBUG:
        logger.info("Creating database tables...")
        Base.metadata.create_all(bind=engine)
        logger.info("Database tables created")


@app.on_event("shutdown")
async def shutdown_event():
    """
    Shutdown event handler
    """
    logger.info(f"Shutting down {settings.APP_NAME}")


@app.get("/")
async def root():
    """
    Root endpoint - API information
    """
    return {
        "name": settings.APP_NAME,
        "version": settings.APP_VERSION,
        "status": "running",
        "docs": "/docs",
        "redoc": "/redoc",
    }


@app.get("/health")
async def health_check():
    """
    Health check endpoint

    Returns API health status
    """
    return {
        "status": "healthy",
        "version": settings.APP_VERSION,
    }


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(
        "brokerage.main:app",
        host="0.0.0.0",
        port=8000,
        reload=settings.DEBUG,
    )
