import logging

from db.deps import get_ro_session
from exceptions.auth_exception import AuthException
from exceptions.token import TokenException
from fastapi import Depends, Request
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from helpers.auth_helper import AuthHelper
from providers.auth_provider import AuthProvider
from settings.project_settings import project_settings as ps
from sqlalchemy.orm import Session

logger = logging.getLogger("uvicorn.error")


def get_user_data(user_uuid: str, request: Request) -> dict:
    """Fetches user data from the auth service and caches it in the request state.
    This is to avoid making multiple requests to the auth service for the same user.

    Args:
        user_uuid (str): The ID of the user to fetch.
        request (Request): The FastAPI request object.
    """

    # Check if we already have data for this user
    if hasattr(request.state, "user_data_cache") and user_uuid in request.state.user_data_cache:
        return request.state.user_data_cache[user_uuid]

    # If first time, fetch
    user_data = AuthProvider.get_user_full_data(user_uuid)
    if user_data is None:
        raise AuthException.User_Not_Found()

    # Initialize cache if needed
    if not hasattr(request.state, "user_data_cache"):
        request.state.user_data_cache = {}

    request.state.user_data_cache[user_uuid] = user_data
    return user_data


def auth_user(
    request: Request,
    http_auth: HTTPAuthorizationCredentials | None = Depends(HTTPBearer(auto_error=False)),
    session: Session = Depends(get_ro_session),
) -> None:
    """Dependency that checks if the user is authenticated.
        Makes sure that the endpoint is not accessed without a valid token.

    Args:
        request (Request): The FastAPI request object.
        http_auth (HTTPAuthorizationCredentials | None, optional): The HTTP Bearer token.
        session (Session, optional): The database session.
    """
    if not http_auth:
        raise TokenException.Invalid_Token()

    user_data = get_user_data(AuthHelper.get_uuid_from_token(http_auth.credentials), request)

    AuthHelper(
        session=session,
        token=http_auth.credentials,
        executed_path=request.url.path,
        method=request.method,
        user_data=user_data,
    ).user_is_valid()


def get_current_uuid(request: Request) -> str:
    """Dependency that extracts the user UUID from the token.
    Args:
        request (Request): The FastAPI request object.
    """
    raw_token = request.headers.get("Authorization").split()[1]
    return AuthHelper.get_uuid_from_token(raw_token)


class IsAuthorized:
    """
    Check if the user can perform the listed permissions, and block access if they can't
    Usage example:

    `@router.put("/{pk}", dependencies=[Depends(IsAuthorized(["update_revision_items"]))])`
    """

    def __init__(self, permissions: list[str]):
        assert permissions is not None, "permissions should not be None"
        self.perms = permissions
        self.system = ps.SYSTEM_NAME

    def __call__(
        self,
        request: Request,
        session: Session = Depends(get_ro_session),
        http_auth: HTTPAuthorizationCredentials | None = Depends(HTTPBearer(auto_error=False)),
    ) -> bool:
        # In local and testing environments, we don't need to check permissions
        if ps.Environment.lower() in ["local", "testing"]:
            return True

        user_uuid = AuthHelper.get_uuid_from_token(http_auth.credentials)
        if not AuthProvider.user_can_do(user_uuid=user_uuid, system=self.system, perms=self.perms):
            raise AuthException.User_Not_Allowed()

        return True
