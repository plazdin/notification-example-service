from datetime import datetime
from typing import Literal

from fastapi import Query
from pydantic import Field
from schemas.base import CamelModel
from schemas.external.pagination import InputPagination, OutputPagination


class InputRead(CamelModel):
    ids: list[int] = Field(..., description="List of all notification ids to be readed", examples=[[1, 2, 3, 4]])


class InputMarkAllRead(CamelModel):
    system_name: Literal["NEXUS", "EXAMPLE"] = Field(
        ..., description="System name to mark all notifications as read for"
    )


class OutputNotifications(CamelModel):
    id: int = Field(...)
    message: str = Field(..., examples=["Peritaje mecánico para cliente <name> finalizado exitosamente!"])
    title: str = Field(..., description="Subject of the notification", examples=["MECHANICAL REVISION"])
    topic: str = Field(..., examples=["Main context of the notification"])
    system_name: str = Field(
        ..., description="System name that identifies the notification source", examples=["NEXUS", "EXAMPLE"]
    )
    object_id: str | int | None = Field(..., examples=["Id of the context object"])
    read_at: datetime | None = Field(...)
    attachments: list[str] = Field(
        ...,
        description="List of files uuids attached to the message",
        examples=["557cf6e9-f8e5-4b45-b806-0cd3e1b8bd81", "c79665ae-f80f-45f2-acab-a36d57895516"],
    )
    was_read: bool = Field(..., examples=[True, False])
    created_at: datetime = Field(...)


class OutputFilterNotifications(OutputPagination):
    items: list[OutputNotifications]


class InputNotification(CamelModel):
    recipients_uuids: list[str] = Field(
        ...,
        max_length=36,
        description="List of user uuids that will receive the notification",
        examples=[["4f3e0b9f-9a9f-4c4a-9c4a-9f4a9f4a9f4a", "550e8400-e29b-41d4-a716-446655440000"]],
    )
    message: str = Field(
        ..., max_length=300, examples=["Peritaje mecánico para cliente <name> finalizado exitosamente!"]
    )
    title: str = Field(..., max_length=40, description="Subject of the notification", examples=["MECHANICAL REVISION"])
    topic: str = Field(..., max_length=100, examples=["Main context of the notification"])
    object_id: str | None = Field(None, max_length=36, examples=["Id of the context object"])
    attachments: list[str] = Field(
        [],
        max_length=500,
        description="List of files uuids attached to the message",
        examples=["557cf6e9-f8e5-4b45-b806-0cd3e1b8bd81", "c79665ae-f80f-45f2-acab-a36d57895516"],
    )


class InputFilterNotifications(InputPagination):
    created_at_from: datetime | None = Field(None, examples=["2024-01-01T00:00:00"])
    created_at_to: datetime | None = Field(None, examples=["2024-01-01T00:00:00"])
    was_read: bool | None = Field(None, examples=[True, False])
    system_name: Literal["NEXUS", "EXAMPLE"] = Field(
        Query(..., description="Filter by system name", examples=["NEXUS", "EXAMPLE"])
    )
