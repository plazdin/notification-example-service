from pydantic import BaseModel, Field


class InputNotification(BaseModel):
    recipients_uuids: list[str] = Field(
        ...,
        max_length=36,
        description="List of user uuids that will receive the notification",
        examples=[["4f3e0b9f-9a9f-4c4a-9c4a-9f4a9f4a9f4a", "550e8400-e29b-41d4-a716-446655440000"]],
    )
    message: str = Field(
        ...,
        max_length=300,
        description="Content body of the notification sent to the user",
        examples=["Peritaje mecánico para cliente <name> finalizado exitosamente!"],
    )
    title: str = Field(
        ...,
        max_length=40,
        description="Subject of the notification",
        examples=["MECHANICAL REVISION"],
    )
    topic: str = Field(
        ...,
        max_length=100,
        description="Main context or category of the notification",
        examples=["mechanical-revision"],
    )
    system_name: str = Field(
        ...,
        max_length=50,
        description="Name of the originating system or microservice that emitted the notification",
        examples=["NEXUS", "EXAMPLE"],
    )
    object_id: str | None = Field(
        None,
        max_length=36,
        description="Optional UUID of the domain object this notification relates to",
        examples=["557cf6e9-f8e5-4b45-b806-0cd3e1b8bd81"],
    )
    attachments: list[str] = Field(
        [],
        max_length=500,
        description="List of files uuids attached to the message",
        examples=["557cf6e9-f8e5-4b45-b806-0cd3e1b8bd81", "c79665ae-f80f-45f2-acab-a36d57895516"],
    )
