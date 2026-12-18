class DomainError(Exception):
    code = "ERROR_INTERNO"
    status_code = 500
    message = (
        "Error interno al procesar la operación. Consulta el registro con la referencia indicada."
    )

    def __init__(self, detail: str = ""):
        super().__init__(detail or self.message)


class Invalid(DomainError):
    code, status_code, message = "DATOS_INVALIDOS", 422, "Revisa los datos enviados."


class BadImage(DomainError):
    code, status_code, message = (
        "IMAGEN_INVALIDA",
        422,
        "Imagen dañada o formato incompatible. Utiliza JPEG, PNG o WebP.",
    )


class Large(DomainError):
    code, status_code, message = (
        "IMAGEN_GRANDE",
        413,
        "La imagen supera 8 MiB o 16 megapíxeles. Reduce su tamaño.",
    )


class Missing(DomainError):
    code, status_code, message = "NO_ENCONTRADO", 404, "No se encontró el recurso solicitado."


class Incomplete(DomainError):
    code, status_code, message = (
        "ESCANEO_INCOMPLETO",
        409,
        "Faltan orientaciones válidas. Completa el círculo antes de guardar.",
    )


class Conflict(DomainError):
    code, status_code, message = (
        "CONFLICTO",
        409,
        "El registro ha cambiado. Vuelve a abrir la ficha.",
    )


class Busy(DomainError):
    code, status_code, message = (
        "SATURADO",
        429,
        "El motor está ocupado. Vuelve a intentarlo en unos instantes.",
    )


class LoginRequired(DomainError):
    code, status_code, message = "ACCESO_REQUERIDO", 401, "Inicia sesión para continuar."


class Forbidden(DomainError):
    code, status_code, message = "ACCESO_DENEGADO", 403, "Acceso denegado."


class Unavailable(DomainError):
    code, status_code, message = (
        "MOTOR_NO_DISPONIBLE",
        503,
        "El proceso de reconocimiento no está disponible. Reinicia el servicio.",
    )


class StorageFailure(DomainError):
    code, status_code, message = (
        "BASE_DATOS_NO_DISPONIBLE",
        503,
        "SQLite no puede completar la operación. Comprueba el espacio y los permisos.",
    )


class KeyFailure(DomainError):
    code, status_code, message = (
        "CIFRADO_INVALIDO",
        503,
        "No se puede verificar el registro cifrado. Comprueba las claves de la instalación.",
    )


class WrongFace(DomainError):
    code, status_code, message = (
        "ROSTRO_DISTINTO",
        409,
        "El rostro no coincide con la persona de la ficha.",
    )
