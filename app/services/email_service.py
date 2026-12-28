import logging

from providers.email_provider import EmailProvider

logger = logging.getLogger(f"app.{__name__}")


class EmailService:
    """Orchestrates email sending. Delegates actual SMTP dispatch to EmailProvider."""

    @staticmethod
    async def send_password_recovery(recipient: str, recovery_url: str) -> None:
        """Sends a password recovery email."""
        await EmailProvider.send_password_recovery(recipient=recipient, recovery_url=recovery_url)

    @staticmethod
    async def send_pricing_done(recipients: list[str], user_name: str, finish_date: str, license_plate: str) -> None:
        """Sends a pricing finalized notification email."""
        await EmailProvider.send_pricing_done(
            recipients=recipients,
            user_name=user_name,
            finish_date=finish_date,
            license_plate=license_plate,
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
        await EmailProvider.send_mechanic_revision(
            recipients=recipients,
            header=header,
            cc_id=cc_id,
            vehicle_display_name=vehicle_display_name,
            license_plate=license_plate,
            km=km,
            seller=seller,
            revision_status=revision_status,
            system_name=system_name,
        )

    @staticmethod
    async def send_mechanic_report(recipients: list[str], subject: str, csv_content: bytes) -> None:
        """Sends a mechanical report email with CSV attachment."""
        await EmailProvider.send_mechanic_report(recipients=recipients, subject=subject, csv_content=csv_content)

    @staticmethod
    async def send_reschedule_appointment(
        recipient: str,
        user_name: str,
        subsidiary_name: str,
        comercial_case: str,
        original_date: str,
    ) -> None:
        """Sends an appointment reschedule notification email."""
        await EmailProvider.send_reschedule_appointment(
            recipient=recipient,
            user_name=user_name,
            subsidiary_name=subsidiary_name,
            comercial_case=comercial_case,
            original_date=original_date,
        )

    @staticmethod
    async def send_genesis_ticket(
        recipients: list[str],
        subject: str,
        body_message: str,
        redirect_url: str | None,
    ) -> None:
        """Sends a Genesis ticket notification email."""
        await EmailProvider.send_genesis_ticket(
            recipients=recipients,
            subject=subject,
            body_message=body_message,
            redirect_url=redirect_url,
        )
