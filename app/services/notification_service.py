import logging
from datetime import datetime
from typing import Any

from models.notification import Notification
from repositories.notification_repository import NotificationRepository
from schemas.external.notification_schemas import OutputNotifications
from sqlalchemy.orm import Session

logger = logging.getLogger("uvicorn.error")


class NotificationService:
    def __init__(self, session: Session):
        self.repository = NotificationRepository(session)

    def filter(
        self,
        current_user_uuid: str,
        created_at_from: datetime | None = None,
        created_at_to: datetime | None = None,
        was_read: bool | None = None,
        system_name: str | None = None,
        pagination_params: dict | None = None,
    ) -> tuple[list[Notification], int]:
        filters = self.repository.build_filters(
            {
                "current_user_uuid": current_user_uuid,
                "created_at_from": created_at_from,
                "created_at_to": created_at_to,
                "was_read": was_read,
                "system_name": system_name,
            }
        )
        if pagination_params is not None:
            notifications = self.repository.paginate(filters, **pagination_params)
            total_objs = self.repository.filter_count(filters)
        else:
            notifications = self.repository.filter(filters)
            total_objs = len(notifications)

        return notifications, total_objs

    @staticmethod
    def to_ws_payload(notification: Notification) -> dict[str, Any]:
        """
        Serializes a Notification the same way GET /notifications does (camelCase),
        so WS clients and the REST endpoint see the same shape.
        """
        return OutputNotifications.model_validate(notification).model_dump(mode="json", by_alias=True)

    def mark_as_read(
        self, current_user_uuid: str, notification_ids: list[int] | None = None, system_name: str | None = None
    ) -> None:
        self.repository.mark_as_read(current_user_uuid, notification_ids, system_name)

    def save_notification(self, notif_payload: dict[str, Any]) -> list[Notification]:
        """
        Saves a notification for multiple recipients.
        """
        recipients = notif_payload.pop("recipients_uuids")
        notifs: list[Notification] = [
            Notification(**notif_payload, recipient_uuid=recipient) for recipient in recipients
        ]

        saved_notifs = [self.repository.save(notif) for notif in notifs]
        logger.info(f"Total saved notifications: {len(saved_notifs)}")
        return saved_notifs
