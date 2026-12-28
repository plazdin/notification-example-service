import asyncio
import logging

from exceptions.notification_exception import NotificationException
from fastapi import WebSocket
from helpers.auth_helper import AuthHelper
from providers.auth_provider import AuthProvider

logger = logging.getLogger("uvicorn.error")


class SocketManager:
    _instance: "SocketManager | None" = None
    _active_conns: dict[str, WebSocket] = {}

    def __new__(cls) -> "SocketManager":
        if cls._instance is None:
            cls._instance = super(SocketManager, cls).__new__(cls)
        return cls._instance

    def __init__(self) -> None:
        pass

    async def disconnect(self, ws_id: str) -> None:
        self._active_conns.pop(ws_id)
        logger.info(f"{ws_id} disconected and removed from active cons. Total: {len(self._active_conns)}")

    def get_user_websockets(self, user_uuid: str, system_name: str) -> list[WebSocket]:
        """
        Gets all websockets related to the user_uuid and system_name if there's any
        """
        prefix = f"{user_uuid}:{system_name}:"
        websockets = set()
        websockets.update([ws for ws_uuid, ws in self._active_conns.items() if ws_uuid.startswith(prefix)])
        logger.debug(f"Total ws per user {user_uuid}:{system_name}: {len(websockets)}")
        return list(websockets)

    def get_ws_key(self, ws: WebSocket) -> str:
        for key, websocket in self._active_conns.items():
            if ws == websocket:
                return key

    async def _safe_notification_send(self, ws: WebSocket, message: str) -> None:
        """
        Safe task to send the notification. If something went wrong, simply removes the ws from the list.
        """
        try:
            await ws.send_json(message)
        except Exception as e:
            logger.debug(e)
            logger.error(f"Something went wrong with ws ({e}). Removing from the list")
            remove_key = self.get_ws_key(ws)
            if remove_key:
                await self.disconnect(remove_key)

    async def send_message(
        self, message: str | dict, user_uuid: str, system_name: str, websocket: WebSocket | None = None
    ) -> None:
        if websocket:
            await self._safe_notification_send(websocket, message)
            logger.info(f"Bell notification sent to {user_uuid} ({system_name})")
            return
        ws_list = self.get_user_websockets(user_uuid, system_name)
        if ws_list:
            tasks = [self._safe_notification_send(ws, message) for ws in ws_list]
            logger.debug(f"Total Tasks: {len(tasks)}")
            await asyncio.gather(*tasks)
            logger.info(f"Bell notification sent to {user_uuid} ({system_name}) on {len(ws_list)} connection(s)")
        return

    async def _check_enabled_user(self, user_uuid: str) -> bool:
        user_data = AuthProvider.get_user_data(user_uuid)

        if not user_data:
            return False
        return user_data["enabled"]

    async def connect(self, ws: WebSocket) -> tuple[str, str, str]:
        """
        Accepts and add the connections linked to the specific uuid to the
        suscription list after get authentication token.
        Returns the current user uuid, system_name and websocket id afterwards
        """

        await ws.accept()
        logger.info("WebSocket connected. Waiting for authentication...")
        try:
            auth_data = await asyncio.wait_for(ws.receive_json(), timeout=5)
        except asyncio.TimeoutError:
            logger.error("Authentication timeout. WebSocket will be closed.")
            raise NotificationException.Auth_Timeout()

        token = auth_data.get("Authentication")

        if token is None:
            logger.error("Token not provided. WebSocket will be closed.")
            raise NotificationException.Token_Not_Provided()
        try:
            current_user_uuid = AuthHelper.get_uuid_from_token(token)
        except Exception:
            raise NotificationException.Token_Not_Provided()

        system_name = auth_data.get("system_name")
        if system_name is None:
            logger.error("system_name was not provided. WebSocket will be closed.")
            raise NotificationException.System_Name_Not_Provided(data={"received_keys": list(auth_data.keys())})
        if system_name not in {"NEXUS", "EXAMPLE"}:
            logger.error(f"Invalid system_name '{system_name}'. WebSocket will be closed.")
            raise NotificationException.Invalid_System_Name(data={"system_name": system_name})

        is_enabled = await self._check_enabled_user(current_user_uuid)
        if not is_enabled:
            raise NotificationException.User_Not_Enabled()
        ws_id = f"{current_user_uuid}:{system_name}:{id(ws)}"
        self._active_conns[ws_id] = ws
        logger.info(
            f"User {current_user_uuid} ({system_name}) authenticated successfully. Current active connections: {len(self._active_conns)}"
        )
        return current_user_uuid, system_name, ws_id

    @classmethod
    async def extraordinary_disconnect(cls, ws: WebSocket) -> None:
        """
        Utility to delete after some unhandled error disconnects the ws..
        """
        for key in list(cls._active_conns.keys()):
            if cls._active_conns[key] is ws:
                del cls._active_conns[key]
                break
