import asyncio
import json
from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, Query, Request, Response, WebSocket, WebSocketDisconnect
from fastapi.responses import StreamingResponse
from pydantic import BaseModel, ConfigDict, Field, StrictBool, StringConstraints

from app.application.access import Access
from app.application.service import Service
from app.domain.errors import Busy, DomainError, Invalid, Large
from app.presentation.errors import payload


class Data(BaseModel):
    model_config = ConfigDict(extra="forbid")


class Login(Data):
    password: str = Field(min_length=12, max_length=128)
    setup: StrictBool = False


class Consent(Data):
    consent: StrictBool


class Begin(Consent):
    target: UUID | None = None


class Rename(Data):
    name: Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=80)]


class Edit(Rename):
    admin: StrictBool | None = None
    password: str | None = Field(default=None, min_length=12, max_length=128)


class Save(Rename):
    scan: UUID


async def image(request: Request):
    data = bytearray()
    async for chunk in request.stream():
        if len(data) + len(chunk) > 8 * 1024**2:
            raise Large()
        data.extend(chunk)
    return bytes(data)


def routes(service: Service, access: Access, origins: set[str], heartbeat: int):
    router = APIRouter(prefix="/api")

    def owner(request: Request):
        return access.require(request.cookies.get("iris"))

    @router.get("/health")
    def health():
        return service.health()

    @router.get("/session")
    def state(request: Request):
        return dict(
            **access.state(request.cookies.get("iris")),
            faceAvailable=service.face_access.available(),
        )

    @router.post("/session")
    async def login(data: Login, response: Response, request: Request):
        token = await access.login(data.password, data.setup)
        return authenticated(token, request, response)

    def authenticated(token: str, request: Request, response: Response):
        response.set_cookie(
            "iris",
            token,
            httponly=True,
            secure=request.url.scheme == "https",
            samesite="strict",
            max_age=3600,
        )
        return {"authenticated": True, "configured": True}

    face_path = "/api/session/face"

    @router.post("/session/face")
    async def begin_face(data: Consent, request: Request, response: Response):
        flow = service.face_access
        flow.cancel(request.cookies.get("iris_face"))
        token, progress = await flow.start(data.consent)
        response.set_cookie(
            "iris_face",
            token,
            httponly=True,
            secure=request.url.scheme == "https",
            samesite="strict",
            path=face_path,
            max_age=45,
        )
        return progress

    @router.post("/session/face/frames")
    async def verify_face(request: Request, response: Response):
        progress, subject = await service.face_access.verify(
            request.cookies.get("iris_face"), await image(request)
        )
        if not subject:
            return progress
        response.delete_cookie("iris_face", path=face_path)
        return authenticated(access.issue(subject), request, response)

    @router.delete("/session/face", status_code=204)
    async def cancel_face(request: Request, response: Response):
        service.face_access.cancel(request.cookies.get("iris_face"))
        response.delete_cookie("iris_face", path=face_path)

    @router.delete("/session", status_code=204)
    async def logout(response: Response, token=Depends(owner)):
        service.expire(token)
        access.logout(token)
        response.delete_cookie("iris")

    @router.post("/scans", status_code=201)
    async def start(data: Begin, token=Depends(owner)):
        return await service.start(token, data.consent, str(data.target) if data.target else None)

    @router.get("/scans/{id}")
    async def progress(id: UUID, token=Depends(owner)):
        return service.progress(str(id), token)

    @router.post("/scans/{id}/frames")
    async def capture(id: UUID, request: Request, token=Depends(owner)):
        return await service.capture(str(id), token, await image(request))

    @router.post("/scans/{id}/finish")
    async def finish(id: UUID, token=Depends(owner)):
        return service.progress(str(id), token, True)

    @router.delete("/scans/{id}", status_code=204)
    async def cancel(id: UUID, token=Depends(owner)):
        service.cancel(str(id), token)

    @router.post("/people", status_code=201)
    async def create(data: Save, token=Depends(owner)):
        return await service.create(str(data.scan), token, data.name)

    @router.get("/people")
    def people(q: str = Query("", max_length=80), page: int = Query(1, ge=1), token=Depends(owner)):
        return service.people(q, page)

    @router.get("/people/{id}")
    def get(id: UUID, token=Depends(owner)):
        return service.person(str(id))

    @router.patch("/people/{id}")
    async def edit(id: UUID, data: Edit, token=Depends(owner)):
        return await service.edit(access, token, str(id), data.name, data.admin, data.password)

    @router.delete("/people/{id}", status_code=204)
    async def delete(id: UUID, token=Depends(owner)):
        await service.delete(str(id), access)

    @router.delete("/people/{id}/expressions", status_code=204)
    def reset_expressions(id: UUID, token=Depends(owner)):
        service.reset_expressions(str(id))

    @router.post("/recognize")
    async def recognize(request: Request, token=Depends(owner)):
        return {"faces": await service.recognizer().process(await image(request))}

    slots = asyncio.Semaphore(12)

    @router.websocket("/video")
    async def video(ws: WebSocket):
        token = ws.cookies.get("iris")
        if ws.headers.get("origin") not in origins or not access.valid(token):
            await ws.close(code=1008)
            return
        await ws.accept()
        if slots.locked():
            await ws.close(code=1013)
            return
        async with slots:
            pipeline = service.recognizer(live=True)
            try:
                while access.valid(token):
                    message = await asyncio.wait_for(ws.receive(), timeout=60)
                    if message["type"] == "websocket.disconnect":
                        return
                    try:
                        data = message.get("bytes")
                        if not data:
                            raise Invalid("Envía una imagen binaria.")
                        if len(data) > 8 * 1024**2:
                            raise Large()
                        # La sesión puede haber caducado mientras esperábamos el fotograma.
                        access.require(token)
                        faces = await pipeline.process(data)
                        access.require(token)
                        await ws.send_json(dict(faces=faces))
                    except DomainError as exc:
                        await ws.send_json(payload(exc))
                await ws.close(code=1008)
            except (WebSocketDisconnect, TimeoutError):
                return
            except Exception as exc:
                err = DomainError()
                err.__cause__ = exc
                await ws.send_json(payload(err))

    subscribers = asyncio.Semaphore(16)

    @router.get("/events")
    async def events(request: Request, token=Depends(owner)):
        if subscribers.locked():
            raise Busy()
        last = request.headers.get("last-event-id", "0")
        if not last.isascii() or not last.isdigit() or len(last) > 16:
            raise Invalid()

        async def stream():
            async with subscribers:
                n = int(last)
                while access.valid(token) and not await request.is_disconnected():
                    n += 1
                    try:
                        data = await asyncio.to_thread(service.health)
                    except DomainError as e:
                        data = payload(e)
                    yield f"id: {n}\nevent: health\ndata: {json.dumps(data)}\n\n"
                    await asyncio.sleep(heartbeat)

        return StreamingResponse(
            stream(), media_type="text/event-stream", headers={"X-Accel-Buffering": "no"}
        )

    return router
