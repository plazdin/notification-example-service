import re

from pydantic import BaseModel, Field, field_validator

EMAIL_REGEX = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


class PasswordRecoveryPayload(BaseModel):
    """Payload for password recovery email."""

    recipient: str = Field(..., description="Recipient email address")
    recovery_url: str = Field(..., description="Password recovery URL with token")


class PricingDonePayload(BaseModel):
    """Payload for pricing finalized notification email."""

    recipients: list[str] = Field(..., description="List of recipient email addresses")
    user_name: str = Field(..., description="Name of the user who finalized pricing")
    finish_date: str = Field(..., description="Date and time when pricing was finalized")
    license_plate: str = Field(..., description="Vehicle license plate")


class MechanicRevisionPayload(BaseModel):
    """Payload for mechanical revision notification email."""

    recipients: list[str] = Field(..., description="List of recipient email addresses")
    header: str = Field(..., description="Email header text (e.g., 'Inicio Peritaje Mecánico')")
    cc_id: int | str = Field(..., description="Commercial case ID")
    vehicle_display_name: str = Field(..., description="Vehicle display name (brand model version year)")
    license_plate: str | None = Field(None, description="Vehicle license plate")
    km: str = Field(..., description="Vehicle kilometers")
    seller: str = Field(..., description="Seller name and team info")
    revision_status: str = Field(default="CREATION", description="Revision status: CREATION, UPDATE, or FINISH")
    system_name: str | None = Field(default=None, description="Requesting system: NEXUS or EXAMPLE, for email branding")


class RescheduleAppointmentPayload(BaseModel):
    """Payload for appointment reschedule notification email."""

    recipient: str = Field(..., description="Recipient email address")
    user_name: str = Field(..., description="Name of the appointment creator")
    subsidiary_name: str = Field(..., description="Subsidiary/branch name")
    comercial_case: str = Field(..., description="Commercial case identifier")
    original_date: str = Field(..., description="Original scheduled date and time")


class GenesisTicketPayload(BaseModel):
    """Payload for Genesis ticket notification email."""

    subject: str = Field(
        "Genesis - Ticket",
        max_length=200,
        description="Email subject",
        examples=["Genesis - Ticket"],
    )
    body_message: str = Field(
        ...,
        max_length=300,
        description="Ticket body message",
        examples=["Tu ticket de reparación ha sido generado correctamente."],
    )
    redirect_url: str | None = Field(
        None,
        description="Optional redirect URL for the ticket button",
        examples=["https://genesis.example.com/ticket/123"],
    )
    recipients: list[str] = Field(
        ...,
        min_length=1,
        description="List of recipient email addresses",
        examples=[["user@example.com", "client@example.com"]],
    )

    @field_validator("recipients")
    @classmethod
    def validate_recipients(cls, recipients: list[str]) -> list[str]:
        for recipient in recipients:
            if not EMAIL_REGEX.match(recipient):
                raise ValueError(f"Invalid email address: {recipient}")
        return recipients
