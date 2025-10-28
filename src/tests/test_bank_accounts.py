"""
Tests for bank account endpoints
"""
import pytest
from fastapi import status


def test_link_bank_account(client, auth_headers):
    """Test linking a bank account"""
    response = client.post("/bank-accounts", headers=auth_headers, json={
        "account_name": "My Checking Account",
        "account_number": "1234567890",
        "routing_number": "021000021",
        "bank_name": "Test Bank"
    })

    assert response.status_code == status.HTTP_201_CREATED
    data = response.json()
    assert data["account_name"] == "My Checking Account"
    assert data["bank_name"] == "Test Bank"
    assert data["is_primary"] == True  # First account should be primary


def test_list_bank_accounts(client, auth_headers, db_session):
    """Test listing bank accounts"""
    # Link an account first
    client.post("/bank-accounts", headers=auth_headers, json={
        "account_name": "Checking",
        "account_number": "123456",
        "routing_number": "987654",
        "bank_name": "Bank A"
    })

    response = client.get("/bank-accounts", headers=auth_headers)

    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    assert len(data) == 1
    assert data[0]["bank_name"] == "Bank A"


def test_deposit_funds(client, auth_headers):
    """Test depositing funds"""
    # Link bank account first
    account_response = client.post("/bank-accounts", headers=auth_headers, json={
        "account_name": "Savings",
        "account_number": "111111",
        "routing_number": "222222",
        "bank_name": "Deposit Bank"
    })
    account_id = account_response.json()["id"]

    # Deposit funds
    response = client.post("/bank-accounts/deposit", headers=auth_headers, json={
        "bank_account_id": account_id,
        "amount": 1000.00,
        "description": "Initial deposit"
    })

    assert response.status_code == status.HTTP_201_CREATED
    data = response.json()
    assert data["type"] == "deposit"
    assert float(data["amount"]) == 1000.00
    assert data["status"] == "completed"


# TODO: Add more test cases
# - test_withdraw_funds
# - test_withdraw_insufficient_funds
# - test_deposit_unauthorized_account
