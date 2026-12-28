import logging
from typing import Any

from api.deps import (
    IsAuthorized,
    auth_user,
    get_current_uuid,
    get_ro_session,
)
from api.ws_deps import SocketManager
from db.deps import get_ro_ws_session, get_session
from exceptions.exception_handler import handle_validation_error, ws_exception_handler
from fastapi import APIRouter, Body, Depends, WebSocket
from fastapi.websockets import WebSocketDisconnect
from pydantic import ValidationError
from schemas.external.notification_schemas import (
    InputFilterNotifications,
    InputMarkAllRead,
    InputRead,
    OutputFilterNotifications,
)
from services.notification_service import NotificationService
from settings.project_settings import project_settings as ps
from sqlalchemy.orm import Session

router = APIRouter()
router = APIRouter(dependencies=[Depends(auth_user)])

ws_router = APIRouter()

logger = logging.getLogger(f"app.{__name__}")
ws_manager = SocketManager()


@ws_router.websocket("")
@ws_exception_handler(show_exceptions=ps.SHOW_EXCEPTIONS)
async def notifications(ws: WebSocket) -> Any:
    """
    Recieves notifications to be saved and, if recipient user is connected, send to them..
    """
    current_user_uuid, system_name, ws_id = await ws_manager.connect(ws)
    try:
        with get_ro_ws_session() as session:
            notifications, total_obj = NotificationService(session).filter(
                current_user_uuid=current_user_uuid, system_name=system_name, was_read=False
            )
            await ws_manager.send_message(
                user_uuid=current_user_uuid,
                system_name=system_name,
                message={"items": [NotificationService.to_ws_payload(n) for n in notifications], "total": total_obj},
                websocket=ws,
            )
    except Exception as e:
        logger.error(e)
        raise e
    while True:
        try:
            # only here to bounce back the message.. This ws does not recieve anything apart from the initial subscription + auth..
            await ws.receive_json()
            await ws.send_json({"message": "Not supported. Use this websocket only for subscribing to notifications."})
        except ValidationError as exc:
            await handle_validation_error(exc, ws)
            continue
        except WebSocketDisconnect:
            await ws_manager.disconnect(ws_id)
            break


@router.get("", dependencies=[Depends(IsAuthorized(["read_notification"]))])
def get_notifications(
    current_user: str = Depends(get_current_uuid),
    filters: InputFilterNotifications = Depends(),
    session: Session = Depends(get_ro_session),
) -> OutputFilterNotifications:
    """
    Obtiene todas las notificaciones del usuario actual.
    """
    notifications, total_obj = NotificationService(session).filter(
        current_user_uuid=current_user,
        created_at_from=filters.created_at_from,
        created_at_to=filters.created_at_to,
        system_name=filters.system_name,
        was_read=filters.was_read,
        pagination_params=filters.pagination_params(),
    )
    return {"items": notifications, "total": total_obj, **filters.page_and_size()}


@router.put("/read", dependencies=[Depends(IsAuthorized(["update_notification"]))])
def read_notifications(
    current_user: str = Depends(get_current_uuid),
    session: Session = Depends(get_session),
    payload: InputRead = Body(),
) -> None:
    """
    Marca las notificaciones especificadas como leídas.
    """
    NotificationService(session).mark_as_read(current_user, payload.ids)


@router.put("/readAll", dependencies=[Depends(IsAuthorized(["update_notification"]))])
def read_all_notifications(
    current_user: str = Depends(get_current_uuid),
    session: Session = Depends(get_session),
    payload: InputMarkAllRead = Body(),
) -> None:
    """
    Marca todas las notificaciones de un sistema como leídas.
    """
    NotificationService(session).mark_as_read(current_user, system_name=payload.system_name)
