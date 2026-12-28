from functools import partial

from exceptions.exception_handler import APIException
from starlette import status


class GenericException:
    Secret_Not_found = partial(
        APIException,
        error_code="Secret_Not_found",
        msg="Archivo de clave secreta no encontrado.",
        status_=status.HTTP_404_NOT_FOUND,
    )

    Path_For_Secret_Not_found = partial(
        APIException,
        error_code="Path_For_Secret_Not_found",
        msg="Ruta para archivo de clave secreta no encontrado.",
        status_=status.HTTP_404_NOT_FOUND,
    )

    Field_Not_Found = partial(
        APIException,
        error_code="Field_Not_Found",
        msg="El campo indicado para el orden no existe.",
        status_=status.HTTP_400_BAD_REQUEST,
    )

    Already_Exists = partial(
        APIException,
        error_code="Already_Exists",
        msg="El registro ya existe.",
        status_=status.HTTP_422_UNPROCESSABLE_ENTITY,
    )

    Not_Implemented = partial(
        APIException,
        error_code="Not_Implemented",
        msg="Funcionalidad no implementada.",
        status_=status.HTTP_501_NOT_IMPLEMENTED,
    )
