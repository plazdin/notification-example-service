import datetime
from datetime import time
from typing import Any

from models.notification import Notification
from repositories.base import ModelRepository
from sqlalchemy import update
from sqlalchemy.orm import Session


class NotificationRepository(ModelRepository):
    model = Notification

    def __init__(self, session: Session) -> None:
        super().__init__(session)

    def build_filters(self, params: dict[str, Any]) -> list[Any]:
        filters = []
        if params.get("current_user_uuid"):
            filters.append(Notification.recipient_uuid == params["current_user_uuid"])
        if params.get("created_at_from"):
            date_from = datetime.datetime.combine(params["created_at_from"], time.min)
            filters.append(Notification.created_at >= date_from)
        if params.get("created_at_to"):
            date_to = datetime.datetime.combine(params["created_at_to"], time.max)
            filters.append(Notification.created_at <= date_to)
        if params.get("was_read") is not None:
            filters.append(
                Notification.read_at.is_not(None) if params["was_read"] is True else Notification.read_at.is_(None)
            )
        if params.get("system_name"):
            filters.append(Notification.system_name == params["system_name"])
        return filters

    def get_notifications(self, current_user_uuid: str) -> list[Notification]:
        return self.session.query(Notification).filter(Notification.recipient_uuid == current_user_uuid).all()

    def mark_as_read(
        self, current_user_uuid: str, notification_ids: list[int] | None = None, system_name: str | None = None
    ) -> None:
        from datetime import datetime

        filters = [Notification.recipient_uuid == current_user_uuid]
        if notification_ids is not None:
            filters.append(Notification.id.in_(notification_ids))
        if system_name is not None:
            filters.append(Notification.system_name == system_name)

        query = update(Notification).where(*filters).values(read_at=datetime.now())
        self.session.execute(query)
        self.session.commit()

    def filter(self, filters: list) -> list[Notification]:
        return self.session.query(Notification).filter(*filters).all()
