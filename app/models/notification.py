import json
from datetime import datetime
from typing import Any

import sqlalchemy as sa
from db.base import Base
from sqlalchemy.orm import Mapped, mapped_column


class Attachment(sa.types.TypeDecorator):
    impl = sa.String(500)
    cache_ok = True

    def process_bind_param(self, value: list[str], dialect) -> None | str:  # type: ignore
        """Serializes a list into a json to be stored"""
        if value is not None:
            return json.dumps(value)

        return value

    def process_result_value(self, value: str, dialect) -> Any:  # type: ignore
        """Restores the json str into a serialized list of str"""
        if value is not None:
            return json.loads(value)

        return value


class Notification(Base):
    __tablename__ = "notification"

    id: Mapped[int] = mapped_column(sa.Integer, primary_key=True, autoincrement=True)
    recipient_uuid: Mapped[str] = mapped_column(sa.String(36), nullable=False)
    message: Mapped[str] = mapped_column(sa.String(300), nullable=False)
    topic: Mapped[str] = mapped_column(sa.String(100), nullable=False)
    title: Mapped[str] = mapped_column(sa.String(40), nullable=False)
    object_id: Mapped[str] = mapped_column(sa.String(36), nullable=True)
    system_name: Mapped[str] = mapped_column(sa.String(50), nullable=False)
    read_at: Mapped[datetime | None] = mapped_column(sa.DATETIME, nullable=True)
    attachments: Mapped[list[str] | None] = mapped_column(Attachment, nullable=True)

    @property
    def was_read(self) -> bool:
        """Returns a simple flag wether the notification was read or not :)"""
        return self.read_at is not None
