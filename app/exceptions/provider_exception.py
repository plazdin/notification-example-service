from functools import partial

from exceptions.exception_handler import APIException
from starlette import status


class ProviderException:
    Auth_Provider_Response_Error = partial(
        APIException,
        error_code="Auth_Provider_Response_Error",
        msg="Ha ocurrido un problema al contactarse con el proveedor externo, intente más tarde.",
        status_=status.HTTP_401_UNAUTHORIZED,
    )

    Auth_Provider_Timeout_Error = partial(
        APIException,
        error_code="Auth_Provider_Timeout_Error",
        msg="El proveedor de autentificación no responde, intente más tarde.",
        status_=status.HTTP_401_UNAUTHORIZED,
    )

    Provider_Response_Error = partial(
        APIException,
        error_code="Provider_Response_Error",
        msg="Ha ocurrido un problema externo a Example, intente más tarde.",
        status_=status.HTTP_400_BAD_REQUEST,
    )
