import uuid
from unittest.mock import patch

import pytest
from helpers.auth_helper import AuthHelper
from models.notification import Notification

BASE_NOTIFICATION_DATA = [
    {
        "recipient_uuid": "550e8400-e29b-41d4-a716-446655440000",
        "title": "Bienvenida",
        "message": "¡Hola! Gracias por unirte a nuestra plataforma.",
        "topic": "Some topic",
        "object_id": None,
        "attachments": [],
        "read_at": None,
        "system_name": "EXAMPLE",
    },
    {
        "recipient_uuid": "550e8400-e29b-41d4-a716-446655440000",
        "title": "Mantenimiento Programado",
        "topic": "Some topic",
        "object_id": 5,
        "message": "El sistema estará fuera de servicio el domingo a las 02:00 AM.",
        "attachments": [str(uuid.uuid4) for _ in range(4)],
        "read_at": None,
        "system_name": "EXAMPLE",
    },
    {
        "recipient_uuid": "550e8400-e29b-41d4-a716-446655440000",
        "title": "Actualización de Seguridad",
        "topic": "Some topic",
        "object_id": "s0m3-uuid-xxxxxx-xxxxxxx",
        "message": "Hemos detectado un nuevo inicio de sesión en tu cuenta.",
        "attachments": [],
        "read_at": None,
        "system_name": "EXAMPLE",
    },
    {
        "recipient_uuid": "550e8400-e29b-41d4-a716-446655440000",
        "title": "Factura Disponible",
        "topic": "Some topic",
        "object_id": None,
        "message": "Tu factura del mes de Marzo ya está lista para descargar.",
        "attachments": [str(uuid.uuid4) for _ in range(2)],
        "read_at": None,
        "system_name": "EXAMPLE",
    },
    {
        "recipient_uuid": "550e8400-e29b-41d4-a716-446655440000",
        "title": "Recordatorio de Cita",
        "topic": "Some topic",
        "object_id": None,
        "message": "Tenés una cita comercial mañana a las 10:00 AM.",
        "attachments": [str(uuid.uuid4) for _ in range(5)],
        "read_at": None,
        "system_name": "EXAMPLE",
    },
]


@pytest.fixture
def created_notifications(temp_session) -> list[Notification]:
    notif_objects = [Notification(**notif) for notif in BASE_NOTIFICATION_DATA]

    session = temp_session()
    session.add_all(notif_objects)
    session.commit()

    refreshed = session.query(Notification).all()
    session.close()
    return refreshed


@pytest.fixture
def created_notifications_mixed_systems(temp_session) -> list[Notification]:
    """
    3 EXAMPLE + 2 NEXUS unread notifications for the same recipient, to test that
    endpoints correctly isolate by system_name instead of mixing both.
    """
    data = [
        {**BASE_NOTIFICATION_DATA[0], "system_name": "EXAMPLE"},
        {**BASE_NOTIFICATION_DATA[1], "system_name": "EXAMPLE"},
        {**BASE_NOTIFICATION_DATA[2], "system_name": "EXAMPLE"},
        {**BASE_NOTIFICATION_DATA[3], "system_name": "NEXUS"},
        {**BASE_NOTIFICATION_DATA[4], "system_name": "NEXUS"},
    ]
    notif_objects = [Notification(**notif) for notif in data]

    session = temp_session()
    session.add_all(notif_objects)
    session.commit()

    refreshed = session.query(Notification).all()
    session.close()
    return refreshed


@pytest.fixture
def mock_user_auth() -> str:
    with patch.object(AuthHelper, "get_uuid_from_token", return_value="550e8400-e29b-41d4-a716-446655440000"):
        yield


@pytest.fixture
def internal_notification_payload() -> dict:
    """Base payload for POST /internal/notification. Tests override only the fields they care about."""
    return {
        "recipients_uuids": ["550e8400-e29b-41d4-a716-446655440000"],
        "message": "Test message",
        "title": "Test title",
        "topic": "",
        "object_id": None,
        "attachments": [],
        "system_name": "NEXUS",
    }


@pytest.fixture
def nexus_notification_payload(internal_notification_payload: dict) -> dict:
    """Payload for POST /internal/notification targeting the NEXUS system."""
    return {**internal_notification_payload, "title": "NEXUS ONLY", "message": "NEXUS message", "system_name": "NEXUS"}


@pytest.fixture
def example_notification_payload(internal_notification_payload: dict) -> dict:
    """Payload for POST /internal/notification targeting the EXAMPLE system."""
    return {
        **internal_notification_payload,
        "title": "EXAMPLE ONLY",
        "message": "EXAMPLE message",
        "system_name": "EXAMPLE",
    }
