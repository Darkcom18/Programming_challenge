"""
API route handlers
"""
# Core routes
from src.api.routes import auth, bank_accounts, instruments, portfolio, trading

# Security routes (Part I)
from src.api.routes import admin, mfa, webhooks

__all__ = [
    # Core routes
    "auth",
    "bank_accounts",
    "instruments",
    "portfolio",
    "trading",
    # Security routes
    "mfa",
    "webhooks",
    "admin",
]
