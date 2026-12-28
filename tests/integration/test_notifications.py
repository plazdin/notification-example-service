import asyncio
import concurrent.futures
import random
from unittest.mock import patch

import pytest
from exceptions.notification_exception import NotificationException
from fastapi.testclient import TestClient
from fastapi.websockets import WebSocketDisconnect
from helpers.auth_helper import AuthHelper
from models.notification import Notification


class TestNotifications:
    URL: str = "/notifications"
    filter_params = {"page": 1, "pageSize": 20, "sortField": "created_at", "sort": "DESC"}

    @pytest.fixture(autouse=True)
    def setup_class(self, authed_client: TestClient, temp_session) -> None:
        self.client = authed_client
        self.session = temp_session()
        yield
        self.session.close()

    @pytest.mark.parametrize(
        "current_user", [("550e8400-e29b-41d4-a716-446655440000", 5), ("550e8400-e29b-41d4-a716-446655440001", 0)]
    )
    def test_create_notification(self, current_user: str, created_notifications: list[Notification]) -> None:
        """Tests that notification list are recieved accoding current user uuid extracted from token"""
        with patch.object(AuthHelper, "get_uuid_from_token", return_value=current_user[0]):
            response = self.client.get(self.URL, params={"systemName": "EXAMPLE"})
            json = response.json()

        assert response.status_code == 200
        assert json["total"] == current_user[1]

    def test_read_notification_list(self, created_notifications: list[Notification]) -> None:
        """Assert specific notifications change read status"""
        with patch.object(AuthHelper, "get_uuid_from_token", return_value="550e8400-e29b-41d4-a716-446655440000"):
            self.client.put(f"{self.URL}/read", json={"ids": [1, 2, 4]})

        notifications = self.session.query(Notification).order_by("id").all()
        assert notifications[0].was_read == True
        assert notifications[1].was_read == True
        assert notifications[2].was_read == False
        assert notifications[3].was_read == True
        assert notifications[4].was_read == False

    def test_read_all_notifications(self, created_notifications: list[Notification]) -> None:
        """Asserts read all notifications for certain user"""

        with patch.object(AuthHelper, "get_uuid_from_token", return_value="550e8400-e29b-41d4-a716-446655440000"):
            self.client.put(f"{self.URL}/readAll", json={"systemName": "EXAMPLE"})

        notifications = self.session.query(Notification).where(Notification.read_at.is_not(None)).all()
        assert len(notifications) == 5

    def test_read_all_only_marks_matching_system(self, created_notifications_mixed_systems: list[Notification]) -> None:
        """
        1. Setup:
           Same recipient with 3 EXAMPLE + 2 NEXUS unread notifications.

        2. Execution:
           PUT /notifications/readAll with body {"systemName": "NEXUS"}.

        3. Expected result:
           Only the 2 NEXUS notifications end up read; the 3 EXAMPLE ones stay unread.
        """
        with patch.object(AuthHelper, "get_uuid_from_token", return_value="550e8400-e29b-41d4-a716-446655440000"):
            self.client.put(f"{self.URL}/readAll", json={"systemName": "NEXUS"})

        read = self.session.query(Notification).where(Notification.read_at.is_not(None)).all()
        unread = self.session.query(Notification).where(Notification.read_at.is_(None)).all()
        assert len(read) == 2
        assert all(n.system_name == "NEXUS" for n in read)
        assert len(unread) == 3
        assert all(n.system_name == "EXAMPLE" for n in unread)

    def test_websocket_handshake(self, mock_user_auth, get_user_data_mocks) -> None:
        """
        Asserts that websocket is connected successfully after an authentication
        """
        with self.client.websocket_connect("/ws") as ws, self.client.websocket_connect("/ws") as ws2:
            ws.send_json({"Authentication": "Token", "system_name": "NEXUS"})
            response = ws.receive_json()
            ws2.send_json({"Authentication": "Token", "system_name": "NEXUS"})
            response2 = ws2.receive_json()
            assert all(key in response.keys() for key in ["items", "total"])
            assert all(key in response2.keys() for key in ["items", "total"])

    @patch("api.ws_deps.asyncio.wait_for")
    def test_websocket_fails_connection(self, mock_auth) -> None:
        """Asserts websocket disconnects auth is not passed, hense an Auth_Timeout is raised"""
        mock_auth.side_effect = asyncio.TimeoutError
        with pytest.raises(WebSocketDisconnect):
            with self.client.websocket_connect("/ws") as ws:
                response = ws.receive_json()
                expected_exc = NotificationException.Auth_Timeout()
                assert response == {"errorCode": expected_exc.error_code, "msg": expected_exc.msg}

                ws.receive_json()

    def test_invalid_auth(self) -> None:
        """Asserts websocket disconnects when auth is not valid"""
        with pytest.raises(WebSocketDisconnect):
            with self.client.websocket_connect("/ws") as ws:
                ws.send_json({"Authentication": None})
                response = ws.receive_json()
                expected_exc = NotificationException.Token_Not_Provided()

                assert response == {"errorCode": expected_exc.error_code, "msg": expected_exc.msg}

                ws.receive_json()

    def test_internal_endpoint(self, mock_user_auth, created_notifications, internal_notification_payload) -> None:
        with self.client.websocket_connect("/ws") as client_1, self.client.websocket_connect("/ws") as client_2:
            client_1.send_json({"Authentication": "Token", "system_name": "NEXUS"})
            client_2.send_json({"Authentication": "Token", "system_name": "NEXUS"})

            response = self.client.post("internal/notification", json=internal_notification_payload)
            assert response.status_code == 200

            notification = client_1.receive_json()
            notification_2 = client_2.receive_json()
            assert notification == notification_2

    def test_internal_endpoint_isolates_by_system_name(
        self, mock_user_auth, nexus_notification_payload, example_notification_payload
    ) -> None:
        """
        1. Setup:
           Same user opens two WS connections: one subscribed to NEXUS, one to EXAMPLE.

        2. Execution:
           POST /internal/notification is called once with system_name=NEXUS and once with system_name=EXAMPLE.

        3. Expected result:
           Each WS connection only receives the notification sent for its own system_name.
        """
        with self.client.websocket_connect("/ws") as nexus_client, self.client.websocket_connect("/ws") as sj_client:
            nexus_client.send_json({"Authentication": "Token", "system_name": "NEXUS"})
            sj_client.send_json({"Authentication": "Token", "system_name": "EXAMPLE"})
            nexus_client.receive_json()  # initial unread batch
            sj_client.receive_json()  # initial unread batch

            self.client.post("internal/notification", json=nexus_notification_payload)
            self.client.post("internal/notification", json=example_notification_payload)

            nexus_notification = nexus_client.receive_json()
            sj_notification = sj_client.receive_json()

            assert nexus_notification["title"] == "NEXUS ONLY"
            assert sj_notification["title"] == "EXAMPLE ONLY"


class TestConcurrentWSConnections:
    URL: str = "/notifications"

    @pytest.fixture(autouse=True)
    def setup_class(self, authed_client: TestClient):
        self.client = authed_client

    @pytest.mark.parametrize("num_connections", random.choices(range(10, 30), k=3))
    def test_concurrent_websocket_connections(self, created_notifications, num_connections: int) -> None:
        """
        Verifies that multiple WebSocket connections can be established concurrently
        without triggering 'Too many connections' errors.

        Each connection triggers get_ro_ws_session which opens a DB session.
        If sessions are not properly managed, this raises:
        (pymysql.err.OperationalError) (1040, 'Too many connections')
        """
        results: dict[int, bool] = {}
        errors: list[BaseException] = []

        def connect_ws(idx: int) -> None:
            try:
                with self.client.websocket_connect("/ws") as ws:
                    ws.send_json({"Authentication": "Token", "system_name": "NEXUS"})
                    response = ws.receive_json()
                    assert "items" in response and "total" in response
                    results[idx] = True
            except BaseException as e:  # noqa: BLE001
                errors.append(e)
                results[idx] = False

        with concurrent.futures.ThreadPoolExecutor(max_workers=num_connections) as executor:
            futures = [executor.submit(connect_ws, i) for i in range(num_connections)]
            concurrent.futures.wait(futures)

        assert len(errors) == 0, f"Connection errors: {errors}"
        assert sum(results.values()) == num_connections, f"Only {sum(results.values())}/{num_connections} succeeded"
