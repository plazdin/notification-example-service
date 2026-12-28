import asyncio
import logging

from api.ws_deps import SocketManager
from db.deps import get_session
from fastapi import APIRouter, Body, Depends
from schemas.internal.notification import InputNotification
from services.notification_service import NotificationService
from sqlalchemy.orm import Session

router = APIRouter()
logger = logging.getLogger("uvicorn.error")


@router.post("")
async def create_notification(session: Session = Depends(get_session), payload: InputNotification = Body()) -> None:
    """
    Crea una notificación y la envía al destinatario a través de WebSocket.
    """
    socket_manager = SocketManager()
    logger.info(f"Notification received. Title: {payload.title}\nRecipients: {payload.recipients_uuids}.")
    notifications = NotificationService(session).save_notification(payload.model_dump())
    tasks = [
        socket_manager.send_message(
            NotificationService.to_ws_payload(notif), notif.recipient_uuid, system_name=notif.system_name
        )
        for notif in notifications
    ]

    if tasks:
        logger.info(f"Sending notification {payload.title} to {len(payload.recipients_uuids)} users.")
        await asyncio.gather(*tasks)
