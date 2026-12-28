import pytest


@pytest.fixture
def password_recovery_payload() -> dict:
    return {
        "recipient": "user@example.com",
        "recovery_url": "https://example.com/reset?token=abc123",
    }


@pytest.fixture
def pricing_done_payload() -> dict:
    return {
        "recipients": ["user1@example.com", "user2@example.com"],
        "user_name": "John Doe",
        "finish_date": "2025-07-23T10:30:00",
        "license_plate": "ABC123",
    }


@pytest.fixture
def mechanic_revision_payload() -> dict:
    return {
        "recipients": ["mechanic@example.com"],
        "header": "Inicio Peritaje Mecánico",
        "cc_id": 42,
        "vehicle_display_name": "Toyota Corolla XEI 2023",
        "license_plate": "XYZ789",
        "km": "15000",
        "seller": "Jane Smith (TEAM A)",
        "revision_status": "CREATION",
    }


@pytest.fixture
def reschedule_appointment_payload() -> dict:
    return {
        "recipient": "seller@example.com",
        "user_name": "Carlos López",
        "subsidiary_name": "Sucursal Centro",
        "comercial_case": "ID 99",
        "original_date": "25/07/2025 14:00",
    }


@pytest.fixture
def genesis_ticket_payload() -> dict:
    return {
        "subject": "Genesis - Ticket",
        "body_message": "Tu ticket ha sido generado correctamente.",
        "redirect_url": "https://genesis.example.com/ticket/123",
        "recipients": ["user@example.com"],
    }
