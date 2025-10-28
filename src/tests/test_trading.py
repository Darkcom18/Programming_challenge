"""
Tests for trading endpoints
"""
import pytest
from decimal import Decimal
from fastapi import status

from src.models.instrument import Instrument
from src.models.bank_account import BankAccount
from src.constants import InstrumentType, OrderSide, OrderStatus


@pytest.fixture
def test_instrument(db_session):
    """Create a test instrument"""
    instrument = Instrument(
        symbol="AAPL",
        name="Apple Inc.",
        type=InstrumentType.STOCK,
        exchange="NASDAQ",
        is_tradable=True,
        current_price=Decimal("150.00")
    )
    db_session.add(instrument)
    db_session.commit()
    db_session.refresh(instrument)
    return instrument


@pytest.fixture
def user_with_balance(client, auth_headers, db_session):
    """Create a user with a funded bank account"""
    # Get the current user from the auth_headers fixture
    from src.repositories.user_repository import user_repository
    user = user_repository.get_by_email(db_session, "test@example.com")

    # Create and link a bank account
    bank_account = BankAccount(
        user_id=user.id,
        account_number="1234567890",
        routing_number="021000021",
        account_type="checking",
        bank_name="Test Bank",
        is_primary=True,
        is_verified=True
    )
    db_session.add(bank_account)
    db_session.commit()

    # Deposit funds
    response = client.post(
        "/bank-accounts/deposit",
        json={
            "amount": 10000.00,
            "description": "Test deposit"
        },
        headers=auth_headers
    )

    assert response.status_code == status.HTTP_200_OK
    return user


def test_place_buy_order_success(client, auth_headers, db_session, test_instrument, user_with_balance):
    """Test placing a successful buy order"""
    # Place a buy order
    response = client.post(
        "/orders",
        json={
            "instrument_id": test_instrument.id,
            "side": "buy",
            "quantity": 10,
            "order_type": "market"
        },
        headers=auth_headers
    )

    assert response.status_code == status.HTTP_201_CREATED
    data = response.json()

    # Verify order details
    assert data["instrument_id"] == test_instrument.id
    assert data["side"] == "buy"
    assert data["quantity"] == "10.00"
    assert data["status"] == "executed"
    assert "filled_price" in data
    assert "filled_at" in data

    # Verify the order was executed
    filled_price = Decimal(data["filled_price"])
    assert filled_price > 0

    # Verify position was created
    positions_response = client.get("/portfolio/positions", headers=auth_headers)
    assert positions_response.status_code == status.HTTP_200_OK
    positions = positions_response.json()

    assert len(positions) == 1
    assert positions[0]["instrument"]["symbol"] == "AAPL"
    assert Decimal(positions[0]["quantity"]) == Decimal("10")


def test_place_sell_order_success(client, auth_headers, db_session, test_instrument, user_with_balance):
    """Test placing a successful sell order"""
    # First, buy some shares to sell
    buy_response = client.post(
        "/orders",
        json={
            "instrument_id": test_instrument.id,
            "side": "buy",
            "quantity": 20,
            "order_type": "market"
        },
        headers=auth_headers
    )
    assert buy_response.status_code == status.HTTP_201_CREATED

    # Now sell some of those shares
    sell_response = client.post(
        "/orders",
        json={
            "instrument_id": test_instrument.id,
            "side": "sell",
            "quantity": 10,
            "order_type": "market"
        },
        headers=auth_headers
    )

    assert sell_response.status_code == status.HTTP_201_CREATED
    data = sell_response.json()

    # Verify sell order details
    assert data["instrument_id"] == test_instrument.id
    assert data["side"] == "sell"
    assert data["quantity"] == "10.00"
    assert data["status"] == "executed"

    # Verify position was updated
    positions_response = client.get("/portfolio/positions", headers=auth_headers)
    positions = positions_response.json()

    assert len(positions) == 1
    assert Decimal(positions[0]["quantity"]) == Decimal("10")  # 20 bought - 10 sold = 10


def test_place_order_insufficient_funds(client, auth_headers, db_session, test_instrument):
    """Test that placing an order with insufficient funds fails"""
    # Try to buy shares worth more than available balance
    response = client.post(
        "/orders",
        json={
            "instrument_id": test_instrument.id,
            "side": "buy",
            "quantity": 1000000,  # Extremely large quantity
            "order_type": "market"
        },
        headers=auth_headers
    )

    assert response.status_code == status.HTTP_400_BAD_REQUEST
    assert "insufficient" in response.json()["detail"].lower()


def test_place_sell_order_insufficient_position(client, auth_headers, db_session, test_instrument, user_with_balance):
    """Test that selling more than owned position fails"""
    # Try to sell shares without owning any
    response = client.post(
        "/orders",
        json={
            "instrument_id": test_instrument.id,
            "side": "sell",
            "quantity": 10,
            "order_type": "market"
        },
        headers=auth_headers
    )

    assert response.status_code == status.HTTP_400_BAD_REQUEST
    assert "insufficient" in response.json()["detail"].lower()


def test_list_orders(client, auth_headers, db_session, test_instrument, user_with_balance):
    """Test listing user's orders"""
    # Place a few orders
    for i in range(3):
        client.post(
            "/orders",
            json={
                "instrument_id": test_instrument.id,
                "side": "buy",
                "quantity": 5,
                "order_type": "market"
            },
            headers=auth_headers
        )

    # List orders
    response = client.get("/orders", headers=auth_headers)

    assert response.status_code == status.HTTP_200_OK
    orders = response.json()

    assert len(orders) >= 3
    for order in orders[:3]:
        assert order["instrument_id"] == test_instrument.id
        assert order["side"] == "buy"
        assert order["status"] == "executed"


def test_get_order_details(client, auth_headers, db_session, test_instrument, user_with_balance):
    """Test getting details of a specific order"""
    # Place an order
    create_response = client.post(
        "/orders",
        json={
            "instrument_id": test_instrument.id,
            "side": "buy",
            "quantity": 5,
            "order_type": "market"
        },
        headers=auth_headers
    )

    order_id = create_response.json()["id"]

    # Get order details
    response = client.get(f"/orders/{order_id}", headers=auth_headers)

    assert response.status_code == status.HTTP_200_OK
    data = response.json()

    assert data["id"] == order_id
    assert data["instrument_id"] == test_instrument.id
    assert data["status"] == "executed"


def test_cancel_order(client, auth_headers, db_session, test_instrument, user_with_balance):
    """Test canceling a pending order"""
    # For this test, we'd need to create a pending order (limit order)
    # Since the mock exchange executes immediately, we'll test the endpoint exists
    # In a real implementation with async order processing, this would work

    # Place an order first
    create_response = client.post(
        "/orders",
        json={
            "instrument_id": test_instrument.id,
            "side": "buy",
            "quantity": 5,
            "order_type": "market"
        },
        headers=auth_headers
    )

    order_id = create_response.json()["id"]

    # Try to cancel (will fail because order is already executed)
    response = client.post(f"/orders/{order_id}/cancel", headers=auth_headers)

    # Should return 400 because order is already executed
    assert response.status_code == status.HTTP_400_BAD_REQUEST
    assert "cannot be cancelled" in response.json()["detail"].lower()


def test_place_order_invalid_instrument(client, auth_headers, user_with_balance):
    """Test that placing an order with invalid instrument fails"""
    response = client.post(
        "/orders",
        json={
            "instrument_id": 99999,  # Non-existent instrument
            "side": "buy",
            "quantity": 10,
            "order_type": "market"
        },
        headers=auth_headers
    )

    assert response.status_code == status.HTTP_404_NOT_FOUND


def test_place_order_unauthorized(client, db_session, test_instrument):
    """Test that placing an order without authentication fails"""
    response = client.post(
        "/orders",
        json={
            "instrument_id": test_instrument.id,
            "side": "buy",
            "quantity": 10,
            "order_type": "market"
        }
    )

    assert response.status_code == status.HTTP_403_FORBIDDEN


def test_portfolio_summary_after_trades(client, auth_headers, db_session, test_instrument, user_with_balance):
    """Test portfolio summary reflects trades correctly"""
    # Get initial balance
    initial_response = client.get("/portfolio/summary", headers=auth_headers)
    initial_data = initial_response.json()
    initial_cash = Decimal(initial_data["cash_balance"])

    # Place a buy order
    buy_response = client.post(
        "/orders",
        json={
            "instrument_id": test_instrument.id,
            "side": "buy",
            "quantity": 10,
            "order_type": "market"
        },
        headers=auth_headers
    )

    buy_price = Decimal(buy_response.json()["filled_price"])
    buy_total = buy_price * 10

    # Check portfolio summary
    summary_response = client.get("/portfolio/summary", headers=auth_headers)
    summary = summary_response.json()

    # Verify cash was deducted
    assert Decimal(summary["cash_balance"]) == initial_cash - buy_total

    # Verify position value is tracked
    assert Decimal(summary["total_value"]) > 0
    assert len(summary["positions"]) == 1
