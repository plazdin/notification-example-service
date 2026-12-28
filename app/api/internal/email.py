import json
import logging

from fastapi import APIRouter, BackgroundTasks, Body, File, UploadFile
from schemas.internal.email import (
    GenesisTicketPayload,
    MechanicRevisionPayload,
    PasswordRecoveryPayload,
    PricingDonePayload,
    RescheduleAppointmentPayload,
)
from services.email_service import EmailService

router = APIRouter()
logger = logging.getLogger(f"app.{__name__}")


@router.post("/passwordRecovery", status_code=200)
async def send_password_recovery_email(
    background_tasks: BackgroundTasks,
    payload: PasswordRecoveryPayload = Body(...),
) -> None:
    """
    Sends a password recovery email to the specified recipient.
    Internal endpoint — called by the Auth (Gandalf) backend.
    """
    logger.info("Sending password recovery email to %s", payload.recipient)
    background_tasks.add_task(
        EmailService.send_password_recovery,
        recipient=payload.recipient,
        recovery_url=payload.recovery_url,
    )


@router.post("/pricingDone", status_code=200)
async def send_pricing_done_email(
    background_tasks: BackgroundTasks,
    payload: PricingDonePayload = Body(...),
) -> None:
    """
    Sends a pricing finalized notification email.
    Internal endpoint — called by the Ares backend.
    """
    logger.info("Sending pricing done email to %s recipients", len(payload.recipients))
    background_tasks.add_task(
        EmailService.send_pricing_done,
        recipients=payload.recipients,
        user_name=payload.user_name,
        finish_date=payload.finish_date,
        license_plate=payload.license_plate,
    )


@router.post("/mechanicRevision", status_code=200)
async def send_mechanic_revision_email(
    background_tasks: BackgroundTasks,
    payload: MechanicRevisionPayload = Body(...),
) -> None:
    """
    Sends a mechanical revision notification email.
    Internal endpoint — called by the Ares backend.
    """
    logger.info("Sending mechanic revision email to %s recipients", len(payload.recipients))
    background_tasks.add_task(
        EmailService.send_mechanic_revision,
        recipients=payload.recipients,
        header=payload.header,
        cc_id=payload.cc_id,
        vehicle_display_name=payload.vehicle_display_name,
        license_plate=payload.license_plate if payload.license_plate is not None else "",
        km=payload.km,
        seller=payload.seller,
        revision_status=payload.revision_status,
        system_name=payload.system_name,
    )


@router.post("/mechanicReport", status_code=200)
async def send_mechanic_report_email(
    background_tasks: BackgroundTasks,
    recipients: str = Body(..., description="JSON-encoded list of recipient emails", media_type="application/json"),
    subject: str = Body(..., media_type="application/json"),
    file: UploadFile = File(...),
) -> None:
    """
    Sends a mechanical report email with CSV attachment.
    Internal endpoint — called by the Ares backend.

    This endpoint uses multipart/form-data because it includes a file upload.
    The recipients and subject are sent as form fields alongside the file.
    """
    recipients_list: list[str] = json.loads(recipients)
    logger.info("Sending mechanic report email to %s recipients", len(recipients_list))
    csv_content = await file.read()
    background_tasks.add_task(
        EmailService.send_mechanic_report,
        recipients=recipients_list,
        subject=subject,
        csv_content=csv_content,
    )


@router.post("/rescheduleAppointment", status_code=200)
async def send_reschedule_appointment_email(
    background_tasks: BackgroundTasks,
    payload: RescheduleAppointmentPayload = Body(...),
) -> None:
    """
    Sends an appointment reschedule notification email.
    Internal endpoint — called by the Sunny backend.
    """
    logger.info("Sending reschedule appointment email to %s", payload.recipient)
    background_tasks.add_task(
        EmailService.send_reschedule_appointment,
        recipient=payload.recipient,
        user_name=payload.user_name,
        subsidiary_name=payload.subsidiary_name,
        comercial_case=payload.comercial_case,
        original_date=payload.original_date,
    )


@router.post("/genesisTicket", status_code=200)
async def send_genesis_ticket_email(
    background_tasks: BackgroundTasks,
    payload: GenesisTicketPayload = Body(...),
) -> None:
    """
    Sends a Genesis ticket notification email.
    Internal endpoint — called by another backend.
    """
    logger.info("Sending genesis ticket email to %s recipients", len(payload.recipients))
    background_tasks.add_task(
        EmailService.send_genesis_ticket,
        recipients=payload.recipients,
        subject=payload.subject,
        body_message=payload.body_message,
        redirect_url=payload.redirect_url,
    )
