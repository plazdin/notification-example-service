import re
from typing import Any, Callable

import sentry_sdk
from fastapi import FastAPI, HTTPException, Request, WebSocket, status
from fastapi.responses import JSONResponse
from fastapi.websockets import WebSocketDisconnect, WebSocketState
from pydantic import BaseModel, ValidationError


class ErrorResponse(BaseModel):
    errorCode: str
    msg: str
    data: Any | None = None
    exc: str | None = None


def is_camel_snake_case(value: str) -> bool:
    pattern = r"^[A-Z][a-z0-9]*(_[A-Z][a-z0-9]*)*$"
    return bool(re.match(pattern, value))


class WSException(Exception):
    """
    WebSocket base class for exceptions.

    Attrs:
        error_code (str)  : código en Camel_Snake_Case
        msg (str)         : legible message
        close_code (int)  : RFC 6455 closing. (default 1008 - Policy Violation, use fastapi.status.WS_**)
        data (Any)        : optional data to return
        sentry_report (bool): if true, reports to sentry before closing websocket connection.
    """

    def __init__(
        self,
        *,
        error_code: str,
        msg: str,
        close_code: int = status.WS_1006_ABNORMAL_CLOSURE,
        data: Any | None = None,
        sentry_report: bool = False,
    ) -> None:
        assert is_camel_snake_case(error_code), "error_code must be in Camel_Snake_Case format"
        super().__init__(msg)
        self.error_code = error_code
        self.msg = msg
        self.close_code = close_code
        self.data = data
        self.sentry_report = sentry_report

    def __str__(self) -> str:
        return f"{self.error_code}: {self.msg} (ws:{self.close_code})"


def ws_exception_handler(show_exceptions: bool = False) -> Callable:
    """
    Because of the nature of websockets, this is designed arround the idea of no responses, rather
    an open channel, as starlette cannot generalize both requests and websockets as the same objects
    when handling excs
    """

    def decorator(func: Callable) -> Callable:
        from functools import wraps

        @wraps(func)
        async def wrapper(*args: Any, **kwargs: Any) -> None:
            websocket: WebSocket = next(v for v in kwargs.values() if isinstance(v, WebSocket))
            if not websocket:
                for arg in args:
                    if isinstance(arg, WebSocket):
                        websocket = arg
                        break
            try:
                await func(*args, **kwargs)
            # handled exceptions
            except WSException as exc:
                if exc.sentry_report:
                    sentry_sdk.capture_exception(exc)
                payload = ErrorResponse(
                    errorCode=exc.error_code,
                    msg=exc.msg,
                    data=exc.data,
                    exc=str(exc) if show_exceptions else None,
                ).model_dump(exclude_none=True)
                if websocket.client_state == WebSocketState.CONNECTED:
                    await websocket.send_json(payload)
                    await websocket.close(code=exc.close_code)

            # when client disconects, generally
            except WebSocketDisconnect:
                pass

            # unhandled errors
            except Exception as exc:
                payload = ErrorResponse(
                    errorCode="Internal_Server_Error",
                    msg="Internal Server Error",
                    exc=str(exc) if show_exceptions else None,
                ).model_dump(exclude_none=True)
                if websocket.client_state == WebSocketState.CONNECTED:
                    from api.ws_deps import SocketManager

                    await websocket.send_json(payload)
                    await websocket.close(code=1011)
                    await SocketManager.extraordinary_disconnect(websocket)

        return wrapper

    return decorator


async def handle_validation_error(exc: ValidationError, websocket: WebSocket) -> None:
    payload = ErrorResponse(
        errorCode="Validation_Error",
        msg="Error while validating input data",
        data=exc.errors(),
    ).model_dump(exclude_none=True)
    if websocket.client_state == WebSocketState.CONNECTED:
        await websocket.send_json(payload)


class APIException(HTTPException):
    """
    Base-class for all application-level exceptions.

    Attrs:
        error_code (str): machine friendly code, Pascal_Case separated by underscores
        msg (str)       : human friendly message
        status_ (str)   : an http status code (use `fastapi.status.*`)
        data (Any)      : optional payload sent back to the client
    """

    def __init__(
        self,
        *,
        error_code: str,
        msg: str,
        status_: int = status.HTTP_400_BAD_REQUEST,
        data: Any | None = None,
        sentry_report: bool = False,
    ) -> None:
        assert is_camel_snake_case(error_code), "error_code must be in Camel_Snake_Case format"

        super().__init__(status_code=status_, detail=msg)
        self.error_code = error_code
        self.msg = msg
        self.data = data
        self.sentry_report = sentry_report

    def __str__(self) -> str:
        return f"{self.error_code}: {self.msg} ({self.status_code})"


def register_exception_handlers(app: FastAPI, show_exceptions: bool = False) -> None:
    """
    Register exception handlers for the FastAPI application.

    Args:
        app (FastAPI): The FastAPI application instance.
        show_exceptions (bool): If True, include exception details in the response.
    """

    # Catch APIException and return a JSON response (handeled exceptions)
    @app.exception_handler(APIException)
    async def api_error_handler(request: Request, exc: APIException) -> JSONResponse:
        payload = ErrorResponse(
            errorCode=exc.error_code,
            msg=exc.msg,
            data=exc.data,
            exc=str(exc) if show_exceptions is True else None,
        ).model_dump(exclude_none=True)

        if exc.sentry_report:
            sentry_sdk.capture_exception(exc)

        return JSONResponse(payload, status_code=exc.status_code)

    # Catch all other exceptions and return a generic error response (unhandeled exceptions)
    @app.exception_handler(Exception)
    async def unhandled_handler(_: Request, exc: Exception) -> JSONResponse:
        payload = ErrorResponse(
            errorCode="Internal_Server_Error",
            msg="Internal Server Error",
            exc=str(exc) if show_exceptions else None,
        ).model_dump(exclude_none=True)

        # No need to report this to Sentry, as it is already handled by the SentryHelper
        return JSONResponse(payload, status.HTTP_500_INTERNAL_SERVER_ERROR)
