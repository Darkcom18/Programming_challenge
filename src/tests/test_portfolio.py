"""
Tests for portfolio endpoints
"""
import pytest
from fastapi import status


def test_get_portfolio_summary(client, auth_headers):
    """Test getting portfolio summary"""
    response = client.get("/portfolio/summary", headers=auth_headers)

    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    assert "total_value" in data
    assert "cash_balance" in data
    assert "positions" in data


def test_get_positions(client, auth_headers):
    """Test getting positions"""
    response = client.get("/portfolio/positions", headers=auth_headers)

    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    assert isinstance(data, list)


def test_get_transactions(client, auth_headers):
    """Test getting transaction history"""
    response = client.get("/portfolio/transactions", headers=auth_headers)

    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    assert isinstance(data, list)


def test_get_cash_balance(client, auth_headers):
    """Test getting cash balance"""
    response = client.get("/portfolio/balance", headers=auth_headers)

    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    assert "cash_balance" in data


# TODO: Add more test cases
# - test_portfolio_performance_calculation
# - test_position_profit_loss
# - test_transaction_filtering
