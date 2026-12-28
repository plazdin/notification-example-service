from functools import partial

from exceptions.exception_handler import APIException
from starlette import status


class AuthException:
    Users_Is_Not_Active = partial(
        APIException,
        error_code="Users_Is_Not_Active",
        msg="El usuario no está activo. Pide a un superusuario para activarlo.",
        status_=status.HTTP_401_UNAUTHORIZED,
    )

    Not_Valid_Token = partial(
        APIException,
        error_code="Not_Valid_Token",
        msg="El token proporcionado no tiene un payload válido.",
        status_=status.HTTP_401_UNAUTHORIZED,
    )
    Token_Expired = partial(
        APIException,
        error_code="Token_Expired",
        msg="El token ha expirado.",
        status_=status.HTTP_401_UNAUTHORIZED,
    )
    User_Not_Found = partial(
        APIException,
        error_code="User_Not_Found",
        msg="El usuario no existe.",
        status_=status.HTTP_403_FORBIDDEN,
    )
    User_Not_Allowed = partial(
        APIException,
        error_code="User_Not_Allowed",
        msg="El usuario no tiene permisos para acceder a este recurso.",
        status_=status.HTTP_403_FORBIDDEN,
    )
