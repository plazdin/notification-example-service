from functools import partial

from exceptions.exception_handler import APIException
from starlette import status


class TokenException:
    Invalid_Token = partial(
        APIException,
        error_code="Invalid_Token",
        msg="El token proporcionado es inválido.",
        status_=status.HTTP_403_FORBIDDEN,
    )
