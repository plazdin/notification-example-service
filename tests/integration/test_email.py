import asyncio
import json
from unittest.mock import AsyncMock, patch

import pytest
from fastapi.testclient import TestClient
from main import app
from providers.email_provider import EmailProvider
from settings.project_settings import project_settings as ps


class TestEmailEndpoints:
    URL = "/internal/email"

    @pytest.fixture(autouse=True)
    def setup_class(self) -> None:
        self.client = TestClient(app)

    # ── passwordRecovery ──────────────────────────────────────────────

    def test_password_recovery_email(self, password_recovery_payload: dict) -> None:
        """
        1. Setup:
           A valid password_recovery_payload fixture with recipient and recovery_url.

        2. Execution:
           POST the payload to /internal/email/passwordRecovery.

        3. Expected result:
           HTTP 200 is returned and EmailProvider.send_password_recovery is called
           once with the correct recipient and recovery_url.
        """
        with patch.object(EmailProvider, "send_password_recovery") as mock_send:
            response = self.client.post(f"{self.URL}/passwordRecovery", json=password_recovery_payload)

            assert response.status_code == 200
            mock_send.assert_called_once_with(
                recipient=password_recovery_payload["recipient"],
                recovery_url=password_recovery_payload["recovery_url"],
            )

    def test_password_recovery_missing_field(self, password_recovery_payload: dict) -> None:
        """
        1. Setup:
           A payload missing the required recovery_url field.

        2. Execution:
           POST the incomplete payload to /internal/email/passwordRecovery.

        3. Expected result:
           HTTP 422 is returned due to the missing required field.
        """
        payload = {"recipient": password_recovery_payload["recipient"]}  # missing recovery_url
        response = self.client.post(f"{self.URL}/passwordRecovery", json=payload)
        assert response.status_code == 422

    # ── pricingDone ───────────────────────────────────────────────────

    def test_pricing_done_email(self, pricing_done_payload: dict) -> None:
        """
        1. Setup:
           A valid pricing_done_payload fixture with recipients, user_name,
           finish_date, and license_plate.

        2. Execution:
           POST the payload to /internal/email/pricingDone.

        3. Expected result:
           HTTP 200 is returned and EmailProvider.send_pricing_done is called
           once with the correct arguments.
        """
        with patch.object(EmailProvider, "send_pricing_done") as mock_send:
            response = self.client.post(f"{self.URL}/pricingDone", json=pricing_done_payload)

            assert response.status_code == 200
            mock_send.assert_called_once_with(
                recipients=pricing_done_payload["recipients"],
                user_name=pricing_done_payload["user_name"],
                finish_date=pricing_done_payload["finish_date"],
                license_plate=pricing_done_payload["license_plate"],
            )

    def test_pricing_done_missing_field(self, pricing_done_payload: dict) -> None:
        """
        1. Setup:
           A payload missing required fields (user_name, finish_date, license_plate).

        2. Execution:
           POST the incomplete payload to /internal/email/pricingDone.

        3. Expected result:
           HTTP 422 is returned due to the missing required fields.
        """
        payload = {"recipients": pricing_done_payload["recipients"]}
        response = self.client.post(f"{self.URL}/pricingDone", json=payload)
        assert response.status_code == 422

    # ── mechanicRevision ──────────────────────────────────────────────

    def test_mechanic_revision_email(self, mechanic_revision_payload: dict) -> None:
        """
        1. Setup:
           A valid mechanic_revision_payload fixture with all required fields
           including recipients, header, cc_id, vehicle_display_name,
           license_plate, km, seller, and revision_status.

        2. Execution:
           POST the payload to /internal/email/mechanicRevision.

        3. Expected result:
           HTTP 200 is returned and EmailProvider.send_mechanic_revision is called
           once with the correct arguments.
        """
        with patch.object(EmailProvider, "send_mechanic_revision") as mock_send:
            response = self.client.post(f"{self.URL}/mechanicRevision", json=mechanic_revision_payload)

            assert response.status_code == 200
            mock_send.assert_called_once_with(
                recipients=mechanic_revision_payload["recipients"],
                header=mechanic_revision_payload["header"],
                cc_id=mechanic_revision_payload["cc_id"],
                vehicle_display_name=mechanic_revision_payload["vehicle_display_name"],
                license_plate=mechanic_revision_payload["license_plate"],
                km=mechanic_revision_payload["km"],
                seller=mechanic_revision_payload["seller"],
                revision_status=mechanic_revision_payload["revision_status"],
                system_name=mechanic_revision_payload.get("system_name"),
            )

    def test_mechanic_revision_default_revision_status(self, mechanic_revision_payload: dict) -> None:
        """
        1. Setup:
           A mechanic_revision_payload with the optional revision_status field omitted.

        2. Execution:
           POST the payload to /internal/email/mechanicRevision.

        3. Expected result:
           HTTP 200 is returned and the provider receives revision_status="CREATION"
           as the default value.
        """
        payload = {k: v for k, v in mechanic_revision_payload.items() if k != "revision_status"}
        with patch.object(EmailProvider, "send_mechanic_revision") as mock_send:
            response = self.client.post(f"{self.URL}/mechanicRevision", json=payload)

            assert response.status_code == 200
            assert mock_send.call_args.kwargs["revision_status"] == "CREATION"

    def test_mechanic_revision_missing_field(self, mechanic_revision_payload: dict) -> None:
        """
        1. Setup:
           A payload missing required fields (header, cc_id, vehicle_display_name,
           license_plate, km, seller).

        2. Execution:
           POST the incomplete payload to /internal/email/mechanicRevision.

        3. Expected result:
           HTTP 422 is returned due to the missing required fields.
        """
        payload = {"recipients": mechanic_revision_payload["recipients"]}
        response = self.client.post(f"{self.URL}/mechanicRevision", json=payload)
        assert response.status_code == 422

    # ── mechanicReport (multipart) ───────────────────────────────────

    def test_mechanic_report_email(self) -> None:
        """
        1. Setup:
           Valid multipart form data with recipients, subject, and a CSV file.

        2. Execution:
           POST the multipart data to /internal/email/mechanicReport.

        3. Expected result:
           HTTP 200 is returned and EmailProvider.send_mechanic_report is called
           once with the correct recipients, subject, and csv_content.
        """
        with patch.object(EmailProvider, "send_mechanic_report") as mock_send:
            response = self.client.post(
                f"{self.URL}/mechanicReport",
                data={"recipients": json.dumps(["report@example.com"]), "subject": "Reporte mecánico"},
                files={"file": ("test.csv", b"col1,col2\nval1,val2", "text/csv")},
            )

            assert response.status_code == 200
            mock_send.assert_called_once_with(
                recipients=["report@example.com"],
                subject="Reporte mecánico",
                csv_content=b"col1,col2\nval1,val2",
            )

    def test_mechanic_report_missing_file(self) -> None:
        """
        1. Setup:
           Form data with recipients and subject but no file attached.

        2. Execution:
           POST the incomplete multipart data to /internal/email/mechanicReport.

        3. Expected result:
           HTTP 422 is returned due to the missing required file field.
        """
        response = self.client.post(
            f"{self.URL}/mechanicReport",
            data={"recipients": json.dumps(["r@example.com"]), "subject": "Test"},
        )
        assert response.status_code == 422

    def test_mechanic_report_missing_recipients(self) -> None:
        """
        1. Setup:
           Form data with a file and subject but no recipients.

        2. Execution:
           POST the incomplete multipart data to /internal/email/mechanicReport.

        3. Expected result:
           HTTP 422 is returned due to the missing required recipients field.
        """
        response = self.client.post(
            f"{self.URL}/mechanicReport",
            data={"subject": "Test"},
            files={"file": ("r.csv", b"a,b\n1,2", "text/csv")},
        )
        assert response.status_code == 422

    # ── rescheduleAppointment ─────────────────────────────────────────

    def test_reschedule_appointment_email(self, reschedule_appointment_payload: dict) -> None:
        """
        1. Setup:
           A valid reschedule_appointment_payload fixture with recipient, user_name,
           subsidiary_name, comercial_case, and original_date.

        2. Execution:
           POST the payload to /internal/email/rescheduleAppointment.

        3. Expected result:
           HTTP 200 is returned and EmailProvider.send_reschedule_appointment is called
           once with the correct arguments.
        """
        with patch.object(EmailProvider, "send_reschedule_appointment") as mock_send:
            response = self.client.post(f"{self.URL}/rescheduleAppointment", json=reschedule_appointment_payload)

            assert response.status_code == 200
            mock_send.assert_called_once_with(**reschedule_appointment_payload)

    def test_reschedule_appointment_missing_field(self, reschedule_appointment_payload: dict) -> None:
        """
        1. Setup:
           A payload missing required fields (subsidiary_name, comercial_case, original_date).

        2. Execution:
           POST the incomplete payload to /internal/email/rescheduleAppointment.

        3. Expected result:
           HTTP 422 is returned due to the missing required fields.
        """
        payload = {
            k: v for k, v in reschedule_appointment_payload.items() if k in ("recipient", "user_name")
        }  # missing subsidiary_name, comercial_case, original_date
        response = self.client.post(f"{self.URL}/rescheduleAppointment", json=payload)
        assert response.status_code == 422

    # ── genesisTicket ─────────────────────────────────────────────────

    def test_genesis_ticket_email(self, genesis_ticket_payload: dict) -> None:
        """
        1. Setup:
           A valid genesis_ticket_payload fixture with body_message, redirect_url,
           and recipients.

        2. Execution:
           POST the payload to /internal/email/genesisTicket.

        3. Expected result:
           HTTP 200 is returned and EmailProvider.send_genesis_ticket is called
           once with the correct arguments.
        """
        with patch.object(EmailProvider, "send_genesis_ticket") as mock_send:
            response = self.client.post(f"{self.URL}/genesisTicket", json=genesis_ticket_payload)

            assert response.status_code == 200
            mock_send.assert_called_once_with(
                recipients=genesis_ticket_payload["recipients"],
                subject=genesis_ticket_payload["subject"],
                body_message=genesis_ticket_payload["body_message"],
                redirect_url=genesis_ticket_payload["redirect_url"],
            )

    def test_genesis_ticket_email_without_redirect_url(self, genesis_ticket_payload: dict) -> None:
        """
        1. Setup:
           A genesis_ticket_payload with the optional redirect_url field omitted.

        2. Execution:
           POST the payload to /internal/email/genesisTicket.

        3. Expected result:
           HTTP 200 is returned and the provider receives redirect_url=None.
        """
        payload = {k: v for k, v in genesis_ticket_payload.items() if k != "redirect_url"}
        with patch.object(EmailProvider, "send_genesis_ticket") as mock_send:
            response = self.client.post(f"{self.URL}/genesisTicket", json=payload)

            assert response.status_code == 200
            mock_send.assert_called_once_with(
                recipients=payload["recipients"],
                subject=payload["subject"],
                body_message=payload["body_message"],
                redirect_url=None,
            )

    def test_genesis_ticket_invalid_email(self, genesis_ticket_payload: dict) -> None:
        """
        1. Setup:
           A payload with an invalid email in recipients.

        2. Execution:
           POST the payload to /internal/email/genesisTicket.

        3. Expected result:
           HTTP 422 is returned due to the invalid email.
        """
        payload = {**genesis_ticket_payload, "recipients": ["not-an-email"]}
        response = self.client.post(f"{self.URL}/genesisTicket", json=payload)
        assert response.status_code == 422

    def test_genesis_ticket_empty_recipients(self, genesis_ticket_payload: dict) -> None:
        """
        1. Setup:
           A payload with an empty recipients list.

        2. Execution:
           POST the payload to /internal/email/genesisTicket.

        3. Expected result:
           HTTP 422 is returned due to the empty recipients list.
        """
        payload = {**genesis_ticket_payload, "recipients": []}
        response = self.client.post(f"{self.URL}/genesisTicket", json=payload)
        assert response.status_code == 422

    def test_genesis_ticket_body_too_long(self, genesis_ticket_payload: dict) -> None:
        """
        1. Setup:
           A payload with a body_message longer than 300 characters.

        2. Execution:
           POST the payload to /internal/email/genesisTicket.

        3. Expected result:
           HTTP 422 is returned due to the body_message exceeding max_length.
        """
        payload = {**genesis_ticket_payload, "body_message": "a" * 301}
        response = self.client.post(f"{self.URL}/genesisTicket", json=payload)
        assert response.status_code == 422

    def test_genesis_ticket_default_subject(self, genesis_ticket_payload: dict) -> None:
        """
        1. Setup:
           A genesis_ticket_payload with the optional subject field omitted.

        2. Execution:
           POST the payload to /internal/email/genesisTicket.

        3. Expected result:
           HTTP 200 is returned and the provider receives subject="Genesis - Ticket"
           as the default value.
        """
        payload = {k: v for k, v in genesis_ticket_payload.items() if k != "subject"}
        with patch.object(EmailProvider, "send_genesis_ticket") as mock_send:
            response = self.client.post(f"{self.URL}/genesisTicket", json=payload)

            assert response.status_code == 200
            mock_send.assert_called_once_with(
                recipients=payload["recipients"],
                subject="Genesis - Ticket",
                body_message=payload["body_message"],
                redirect_url=payload["redirect_url"],
            )

    def test_genesis_ticket_missing_body_message(self, genesis_ticket_payload: dict) -> None:
        """
        1. Setup:
           A payload missing the required body_message field.

        2. Execution:
           POST the incomplete payload to /internal/email/genesisTicket.

        3. Expected result:
           HTTP 422 is returned due to the missing required field.
        """
        payload = {k: v for k, v in genesis_ticket_payload.items() if k != "body_message"}
        response = self.client.post(f"{self.URL}/genesisTicket", json=payload)
        assert response.status_code == 422

    # ── send_email From header ─────────────────────────────────────────

    def test_send_email_from_header_default_example(self, monkeypatch: pytest.MonkeyPatch) -> None:
        """
        1. Setup:
           EMAIL_SENDER and EMAIL_DEFAULT_SENDER_NAME configured.

        2. Execution:
           Call EmailProvider.send_email without a sender_name.

        3. Expected result:
           The From header is "EXAMPLE <no-reply@example.com>".
        """
        monkeypatch.setattr(ps, "EMAIL_SENDER", "no-reply@example.com")
        monkeypatch.setattr(ps, "EMAIL_DEFAULT_SENDER_NAME", "EXAMPLE")
        with patch("aiosmtplib.send", new_callable=AsyncMock) as mock_send:
            asyncio.run(
                EmailProvider.send_email(
                    recipients=["user@example.com"],
                    subject="Test",
                    html_body="<p>Hi</p>",
                )
            )
            msg = mock_send.call_args.args[0]
            assert msg["From"] == "EXAMPLE <no-reply@example.com>"

    def test_send_email_from_header_custom_sender_name(self, monkeypatch: pytest.MonkeyPatch) -> None:
        """
        1. Setup:
           EMAIL_SENDER configured.

        2. Execution:
           Call EmailProvider.send_email with sender_name="GENESIS".

        3. Expected result:
           The From header is "GENESIS <no-reply@example.com>".
        """
        monkeypatch.setattr(ps, "EMAIL_SENDER", "no-reply@example.com")
        with patch("aiosmtplib.send", new_callable=AsyncMock) as mock_send:
            asyncio.run(
                EmailProvider.send_email(
                    recipients=["user@example.com"],
                    subject="Test",
                    html_body="<p>Hi</p>",
                    sender_name="GENESIS",
                )
            )
            msg = mock_send.call_args.args[0]
            assert msg["From"] == "GENESIS <no-reply@example.com>"

    def test_send_genesis_ticket_from_header(self, monkeypatch: pytest.MonkeyPatch) -> None:
        """
        1. Setup:
           EMAIL_SENDER configured.

        2. Execution:
           Call EmailProvider.send_genesis_ticket without a sender_name.

        3. Expected result:
           The From header is "GENESIS <no-reply@example.com>" by default.
        """
        monkeypatch.setattr(ps, "EMAIL_SENDER", "no-reply@example.com")
        with patch("aiosmtplib.send", new_callable=AsyncMock) as mock_send:
            asyncio.run(
                EmailProvider.send_genesis_ticket(
                    recipients=["user@example.com"],
                    subject="Genesis - Ticket",
                    body_message="Tu ticket ha sido generado.",
                    redirect_url=None,
                )
            )
            msg = mock_send.call_args.args[0]
            assert msg["From"] == "GENESIS <no-reply@example.com>"
