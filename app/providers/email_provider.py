import asyncio
import logging
from email.message import EmailMessage
from email.utils import formataddr

import aiosmtplib
from settings.project_settings import project_settings as ps
from templates.genesis_ticket import genesis_ticket_html
from templates.mechanic_revision import mechanic_revision_html
from templates.password_recovery import password_recovery_html
from templates.pricing_done import pricing_done_html
from templates.reschedule_appointment import reschedule_appointment_html

logger = logging.getLogger(f"app.{__name__}")


class EmailProvider:
    """Centralized email sending via SMTP. All email dispatch flows through this class."""

    @staticmethod
    async def send_email(
        recipients: list[str],
        subject: str,
        html_body: str,
        attachments: list[dict] | None = None,
        sender_name: str | None = None,
    ) -> None:
        """
        Sends an HTML email via SMTP with optional file attachments.

        Args:
            recipients: List of recipient email addresses.
            subject: Email subject line.
            html_body: Pre-rendered HTML content.
            attachments: Optional list of dicts with keys: filename (str), content (bytes), maintype (str), subtype (str).
            sender_name: Optional display name for the From header. Defaults to EMAIL_DEFAULT_SENDER_NAME.
        """
        if ps.OVERRIDE_RECEIPT_EMAIL:
            logger.warning(
                f"OVERRIDE_RECEIPT_EMAIL set — redirecting email from {recipients} to {[ps.OVERRIDE_RECEIPT_EMAIL]}"
            )
            recipients = [ps.OVERRIDE_RECEIPT_EMAIL]

        msg = EmailMessage()
        msg["Subject"] = subject
        display_name = sender_name or ps.EMAIL_DEFAULT_SENDER_NAME
        if display_name and ps.EMAIL_SENDER:
            msg["From"] = formataddr((display_name, ps.EMAIL_SENDER))
        else:
            msg["From"] = ps.EMAIL_SENDER
        msg["To"] = ", ".join(recipients)
        msg.set_content(html_body, subtype="html")

        if attachments:
            for att in attachments:
                msg.add_attachment(
                    att["content"],
                    maintype=att.get("maintype", "application"),
                    subtype=att.get("subtype", "octet-stream"),
                    filename=att["filename"],
                )

        max_retries = 3
        retry_delay = 2

        for attempt in range(max_retries):
            try:
                await aiosmtplib.send(
                    msg,
                    hostname=ps.SMTP_HOST,
                    port=ps.SMTP_PORT,
                    start_tls=ps.SMTP_USE_TLS,
                    timeout=20,
                )
                logger.info(f"Email sent to {recipients} (subject: {subject})")
                return
            except Exception as e:
                logger.warning(f"Attempt {attempt + 1} failed: {e}")
                if attempt < max_retries - 1:
                    await asyncio.sleep(retry_delay)
                else:
                    logger.error(f"Final email failure after {max_retries} attempts: {e}")

    @staticmethod
    async def send_password_recovery(recipient: str, recovery_url: str) -> None:
        """Sends a password recovery email."""
        html_body = password_recovery_html({"password_recovery_url": recovery_url})
        await EmailProvider.send_email(
            recipients=[recipient],
            subject="EXAMPLE - Recuperación de contraseña",
            html_body=html_body,
        )

    @staticmethod
    async def send_pricing_done(recipients: list[str], user_name: str, finish_date: str, license_plate: str) -> None:
        """Sends a pricing finalized notification email."""
        html_body = pricing_done_html(
            {
                "user_name": user_name,
                "finish_date": finish_date,
                "license_plate": license_plate,
            }
        )
        await EmailProvider.send_email(
            recipients=recipients,
            subject="Pricing Finalizado",
            html_body=html_body,
        )

    @staticmethod
    async def send_mechanic_revision(
        recipients: list[str],
        header: str,
        cc_id: int | str,
        vehicle_display_name: str,
        license_plate: str,
        km: str,
        seller: str,
        revision_status: str = "CREATION",
        system_name: str | None = None,
    ) -> None:
        """Sends a mechanical revision notification email."""
        html_body = mechanic_revision_html(
            {
                "header": header,
                "cc_id": str(cc_id),
                "vehicle_display_name": str(vehicle_display_name),
                "license_plate": str(license_plate),
                "km": str(km),
                "seller": str(seller),
                "revision_status": revision_status,
                "system_name": system_name,
            }
        )
        await EmailProvider.send_email(
            recipients=recipients,
            subject=header,
            html_body=html_body,
        )

    @staticmethod
    async def send_mechanic_report(
        recipients: list[str], subject: str, csv_content: bytes, filename: str = "mechanical_info.csv"
    ) -> None:
        """Sends a mechanical report email with CSV attachment."""
        attachments = [
            {
                "filename": filename,
                "content": csv_content,
                "maintype": "text",
                "subtype": "csv",
            }
        ]
        await EmailProvider.send_email(
            recipients=recipients,
            subject=subject,
            html_body="<p>Adjunto reporte mecánico.</p>",
            attachments=attachments,
        )

    @staticmethod
    async def send_reschedule_appointment(
        recipient: str,
        user_name: str,
        subsidiary_name: str,
        comercial_case: str,
        original_date: str,
    ) -> None:
        """Sends an appointment reschedule notification email."""
        html_body = reschedule_appointment_html(
            {
                "user_name": user_name,
                "subsidiary_name": subsidiary_name,
                "comercial_case": comercial_case,
                "original_date": original_date,
            }
        )
        await EmailProvider.send_email(
            recipients=[recipient],
            subject="ACCIÓN REQUERIDA: Reprogramación de Turno",
            html_body=html_body,
        )

    @staticmethod
    async def send_genesis_ticket(
        recipients: list[str],
        subject: str,
        body_message: str,
        redirect_url: str | None,
    ) -> None:
        """Sends a Genesis ticket notification email."""
        html_body = genesis_ticket_html({"body_message": body_message, "redirect_url": redirect_url})
        await EmailProvider.send_email(
            recipients=recipients,
            subject=subject,
            html_body=html_body,
            sender_name="GENESIS",
        )
