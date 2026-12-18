import asyncio
import logging
import os
from contextlib import asynccontextmanager
from pathlib import Path
from urllib.parse import urlsplit

from dotenv import load_dotenv
from fastapi import FastAPI, Request
from fastapi.staticfiles import StaticFiles
from sqlalchemy.exc import SQLAlchemyError

from app.application.access import Access
from app.application.service import Service
from app.domain.errors import DomainError, Forbidden, KeyFailure, Large, StorageFailure, Unavailable
from app.infrastructure.persistence.repository import Repository, database
from app.infrastructure.security import Password, Vault
from app.infrastructure.vision.worker import Worker
from app.presentation.errors import failure, handlers
from app.presentation.http import routes

BASE = Path(__file__).resolve().parents[3]


def create():
    load_dotenv(BASE.parent / ".env")
    data = Path(os.getenv("IRIS_DATA", str(BASE / "data")))
    keys = Path(os.getenv("IRIS_KEYS", str(Path.home() / ".iris-local")))
    origins = set(
        os.getenv(
            "IRIS_ORIGINS",
            "http://127.0.0.1:8000,http://localhost:8000,http://localhost:5173,http://127.0.0.1:5173",
        ).split(",")
    )
    hosts = {urlsplit(o).netloc for o in origins}
    threshold = float(os.getenv("IRIS_THRESHOLD", ".48"))
    if not 0 < threshold < 1:
        raise ValueError("IRIS_THRESHOLD debe estar entre cero y uno")
    path = data / "iris.sqlite"
    if not path.exists() and (keys / "initialized").exists():
        raise StorageFailure(
            "Falta la base local. Comprueba IRIS_DATA antes de restaurar una copia."
        )
    if path.exists() and (keys / "initialized").exists() and not (keys / "admin.hash").is_file():
        raise KeyFailure("Falta la credencial de administración. Restaura la copia de claves.")
    vault = Vault(keys, path.exists())
    db = database(path)
    repo = Repository(db, vault)
    access = Access(Password(keys))
    worker = Worker(BASE / "models", os.getenv("IRIS_GPU", "auto") != "0")
    service = Service(worker, repo, threshold)

    async def sweep():
        while True:
            await asyncio.sleep(30)
            service.expire()

    @asynccontextmanager
    async def lifespan(api):
        task = asyncio.create_task(sweep())
        try:
            try:
                await worker.start()
            except Unavailable as e:
                api.state.model_error = e
                logging.error("%s", e)
            logging.info("Motor listo %s", worker.provider)
            yield
        finally:
            task.cancel()
            await asyncio.gather(task, return_exceptions=True)
            await worker.close()
            db.dispose()

    api = FastAPI(
        title="Iris · Reconocimiento local", lifespan=lifespan, docs_url=None, redoc_url=None
    )
    api.state.service = service
    handlers(api)

    @api.middleware("http")
    async def secure(request: Request, call_next):
        if request.headers.get("host") not in hosts or (
            "origin" in request.headers and request.headers["origin"] not in origins
        ):
            return failure(Forbidden("Origen de la solicitud no autorizado."))
        if int(request.headers.get("content-length", 0)) > 8 * 1024**2:
            return failure(Large())
        if request.url.path.startswith("/api/") and hasattr(api.state, "model_error"):
            return failure(api.state.model_error)
        try:
            response = await call_next(request)
        except Exception as exc:
            err: DomainError = (
                StorageFailure() if isinstance(exc, SQLAlchemyError) else DomainError()
            )
            if isinstance(exc, SQLAlchemyError):
                reason = getattr(getattr(exc, "orig", None), "sqlite_errorname", "")
                messages = {
                    "SQLITE_FULL": "SQLite no tiene espacio libre. Libera espacio y vuelve a guardar.",
                    "SQLITE_READONLY": "SQLite está en modo de solo lectura. Revisa los permisos.",
                    "SQLITE_BUSY": "SQLite está ocupado por otra operación. Reintenta en unos segundos.",
                    "SQLITE_CANTOPEN": "SQLite no puede abrir la base local. Revisa la ruta y los permisos.",
                    "SQLITE_CONSTRAINT_TRIGGER": "SQLite ha rechazado la escritura por una restricción de integridad.",
                }
                err = StorageFailure(messages.get(reason, ""))
            err.__cause__ = exc
            response = failure(err)
        response.headers.update(
            {
                "Cache-Control": "no-store",
                "X-Content-Type-Options": "nosniff",
                "X-Frame-Options": "DENY",
                "Permissions-Policy": "camera=(self), microphone=()",
                "Referrer-Policy": "no-referrer",
                "Content-Security-Policy": "default-src 'self'; img-src 'self' data: blob:; media-src 'self' blob:; style-src 'self' 'unsafe-inline'; frame-ancestors 'none'",
            }
        )
        if request.method != "GET":
            logging.info(
                "operación=%s ruta=%s estado=%d",
                request.method,
                getattr(request.scope.get("route"), "path", "?"),
                response.status_code,
            )
        return response

    api.include_router(
        routes(service, access, origins, max(1, int(os.getenv("IRIS_HEARTBEAT", "15"))))
    )
    web = BASE.parent / "front/dist"
    if web.is_dir():
        api.mount("/", StaticFiles(directory=web, html=True))
    return api
