import logging
from uuid import uuid4

from fastapi import Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException

from app.domain.errors import DomainError, Invalid, Missing


def payload(error: DomainError):
    ref = uuid4().hex[:12]
    if error.status_code >= 500:
        cause = error.__cause__ or error
        logging.error("ref=%s code=%s exception=%s", ref, error.code, type(cause).__name__)
    return dict(detail=str(error), status=error.status_code, code=error.code, requestId=ref)


def failure(error):
    return JSONResponse(
        payload(error), status_code=error.status_code, headers={"Cache-Control": "no-store"}
    )


def handlers(api):
    @api.exception_handler(DomainError)
    async def expected(request: Request, exc: DomainError):
        return failure(exc)

    @api.exception_handler(RequestValidationError)
    async def invalid(request: Request, exc: RequestValidationError):
        key = exc.errors()[0]["loc"][-1]
        return failure(
            Invalid(
                {
                    "password": "La contraseña debe tener entre 12 y 128 caracteres.",
                    "name": "Escribe un nombre de 1 a 80 caracteres.",
                    "id": "Identificador no válido.",
                    "page": "La página debe ser un entero positivo.",
                    "consent": "Indica si aceptas el uso de los datos biométricos.",
                }.get(key, Invalid.message)
            )
        )

    @api.exception_handler(HTTPException)
    async def http_error(request, exc):
        if exc.status_code == 404:
            return failure(Missing())
        err = Invalid("Método HTTP no permitido.")
        err.status_code = exc.status_code
        return failure(err)
