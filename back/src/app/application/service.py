import asyncio
from base64 import b64encode
from dataclasses import dataclass, field
from statistics import mean
from time import monotonic

from app.application.access import Access
from app.application.face_access import FaceAccess
from app.application.pipelines import RecognitionPipeline, RegistrationPipeline
from app.application.ports import Gallery, Vision
from app.domain.errors import Busy, Forbidden, Invalid, Missing
from app.domain.faces import SECTORS, Person, Scan


def jpeg(photo: bytes):
    return "data:image/jpeg;base64," + b64encode(photo).decode()


def summary(p: Person):
    return dict(
        id=p.id,
        admin=p.admin,
        name=p.name,
        created=p.created,
        updated=p.updated,
        photo=jpeg(p.photo),
        samples=len(p.samples),
        quality=round(mean(s.face.quality for s in p.samples), 3),
        coverage=len({s.sector for s in p.samples if s.sector >= 0}),
        total=SECTORS,
        expressions=p.expressions,
    )


@dataclass
class Session:
    pipeline: RegistrationPipeline
    last: float = field(default_factory=monotonic)
    locked: bool = False


class Service:
    def __init__(self, vision: Vision, gallery: Gallery, threshold: float):
        self.vision = vision
        self.gallery = gallery
        self.threshold = threshold
        self.face_access = FaceAccess(vision, gallery, threshold)
        self.sessions: dict[str, Session] = {}

    def recognizer(self, live=False):
        return RecognitionPipeline(self.vision, self.gallery, self.threshold, live)

    def expire(self, owner: str | None = None):
        self.face_access.expire()
        for key, s in list(self.sessions.items()):
            if owner == s.pipeline.scan.owner or (not s.locked and monotonic() - s.last > 300):
                self.sessions.pop(key)

    async def start(self, owner, consent, target):
        if not consent:
            raise Forbidden(
                "Se requiere consentimiento explícito para registrar datos biométricos."
            )
        if target:
            await asyncio.to_thread(self.gallery.get, target)
        self.expire()
        if len(self.sessions) >= 16:
            raise Busy()
        scan = Scan(owner, target)
        self.sessions[scan.id] = Session(RegistrationPipeline(self.vision, self.gallery, scan))
        return scan.snapshot()

    def session(self, id, owner):
        self.expire()
        s = self.sessions.get(id)
        if not s or s.pipeline.scan.owner != owner:
            raise Missing("El escaneo ha caducado o no existe. Inicia uno nuevo.")
        if s.locked:
            raise Busy()
        s.last = monotonic()
        return s

    async def capture(self, id, owner, frame):
        s = self.session(id, owner)
        s.locked = True
        try:
            if s.pipeline.scan.ready:
                return s.pipeline.scan.snapshot()
            return await s.pipeline.process(frame)
        finally:
            s.locked = False

    def progress(self, id, owner, finish=False):
        scan = self.session(id, owner).pipeline.scan
        if finish:
            scan.validate()
            return dict(**scan.snapshot(), photo=jpeg(scan.representative()))
        return scan.snapshot()

    def cancel(self, id, owner):
        s = self.sessions.get(id)
        if s and s.pipeline.scan.owner == owner:
            self.sessions.pop(id)
        else:
            raise Missing()

    async def create(self, id, owner, name):
        s = self.session(id, owner)
        s.locked = True
        try:
            p = await s.pipeline.save(name.strip())
            self.sessions.pop(id, None)
            return summary(p)
        finally:
            s.locked = False

    def people(self, q: str, page: int):
        data = [p for p in self.gallery.all() if q.casefold().strip() in p.name.casefold()]
        return dict(total=len(data), items=[summary(p) for p in data[(page - 1) * 12 : page * 12]])

    def person(self, id):
        return summary(self.gallery.get(id))

    def reset_expressions(self, id: str) -> None:
        self.gallery.reset_expressions(id)

    async def edit(
        self,
        access: Access,
        token: str,
        id: str,
        name: str,
        admin: bool | None,
        password: str | None,
    ):
        if not name.strip():
            raise Invalid()
        if admin is not None:
            if not password:
                raise Invalid("Confirma el cambio de perfil con la contraseña de administración.")
            await access.confirm(password)
        access.require(token)
        person = await asyncio.to_thread(self.gallery.edit, id, name.strip(), admin)
        if admin is False:
            access.revoke(id)
        return summary(person)

    async def delete(self, id, access: Access):
        await asyncio.to_thread(self.gallery.delete, id)
        access.revoke(id)

    def health(self):
        self.gallery.ping()
        return {"ok": True, "threshold": self.threshold, **self.vision.status()}
