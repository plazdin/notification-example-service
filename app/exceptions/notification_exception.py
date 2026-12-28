from functools import partial

from exceptions.exception_handler import WSException
from fastapi import status


class NotificationException:
    Auth_Timeout = partial(
        WSException,
        error_code="Auth_Timeout",
        msg='User should send "auth" param within 5 seconds after first connection to persist the websocket.',
        close_code=status.WS_1008_POLICY_VIOLATION,
    )

    Token_Not_Provided = partial(
        WSException,
        error_code="Token_Not_Provided",
        msg="Token was not provided on auth payload.",
        close_code=status.WS_1008_POLICY_VIOLATION,
    )

    User_Not_Enabled = partial(
        WSException,
        error_code="User_Not_Enabled",
        msg="User exists but is not enabled.",
        close_code=status.WS_1008_POLICY_VIOLATION,
    )

    System_Name_Not_Provided = partial(
        WSException,
        error_code="System_Name_Not_Provided",
        msg="system_name was not provided on auth payload.",
        close_code=status.WS_1008_POLICY_VIOLATION,
    )

    Invalid_System_Name = partial(
        WSException,
        error_code="Invalid_System_Name",
        msg="system_name must be one of: NEXUS, EXAMPLE.",
        close_code=status.WS_1008_POLICY_VIOLATION,
    )
