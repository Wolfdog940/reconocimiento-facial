import asyncio
from secrets import token_urlsafe
from time import monotonic

from app.application.pipelines import FacePipeline
from app.application.ports import Gallery, Vision
from app.domain.errors import Busy, Forbidden, Missing
from app.domain.face_login import DENIED, FaceChallenge
from app.domain.faces import Face


class FaceLoginPipeline(FacePipeline[dict]):
    mode = "scan"

    def __init__(self, vision: Vision, gallery: Gallery, threshold: float):
        super().__init__(vision, gallery)
        self.challenge = FaceChallenge()
        self.threshold = threshold

    def consume(self, faces: list[Face]) -> dict:
        c = self.challenge
        if len(faces) > 1:
            raise Forbidden("Solo puede aparecer una persona durante el acceso.")
        if not faces:
            return c.progress("Coloca tu cara dentro del círculo")
        f = faces[0]
        if f.warning or not f.valid() or f.quality < 0.60 or abs(f.roll) > 18:
            return c.progress(f.warning or "Endereza la cabeza y mejora la iluminación")
        rankings, _ = self.gallery.compare(faces)
        best = rankings[0]
        if not best:
            raise Forbidden(DENIED)
        score, person, _ = best[0]
        minimum = max(self.threshold, 0.55 if c.target == 0 else 0.45)
        if (
            score < minimum
            or (len(best) > 1 and score - best[1][0] < 0.06)
            or not self.gallery.get(person).admin
        ):
            raise Forbidden(DENIED)
        return c.advance(f, person)


class FaceAccess:
    def __init__(self, vision: Vision, gallery: Gallery, threshold: float):
        self.vision, self.gallery, self.threshold = vision, gallery, threshold
        self.pending: dict[str, FaceLoginPipeline] = {}
        self.attempts: list[float] = []

    def expire(self):
        now = monotonic()
        self.pending = {token: p for token, p in self.pending.items() if p.challenge.deadline > now}

    def available(self):
        return any(person.admin for person in self.gallery.all())

    async def start(self, consent: bool):
        if not consent:
            raise Forbidden("Acepta la verificación facial antes de iniciar la cámara.")
        if not await asyncio.to_thread(self.available):
            raise Forbidden("Entra con contraseña y asigna el rol de administrador en Personas.")
        self.expire()
        now = monotonic()
        self.attempts = [t for t in self.attempts if now - t < 60]
        if len(self.attempts) >= 5:
            raise Busy(
                "Demasiados intentos de acceso facial. Espera un minuto o usa la contraseña."
            )
        self.attempts.append(now)
        token = token_urlsafe(32)
        pipeline = FaceLoginPipeline(self.vision, self.gallery, self.threshold)
        self.pending[token] = pipeline
        return token, pipeline.challenge.progress()

    def cancel(self, token):
        self.pending.pop(token, None)

    async def verify(self, token, raw: bytes):
        self.expire()
        p = self.pending.get(token)
        if not p:
            raise Missing("La verificación facial ha caducado. Inicia otra.")
        c = p.challenge
        if c.busy:
            raise Busy()
        c.busy = True
        c.frames += 1
        keep = False
        try:
            if c.frames > 180:
                raise Forbidden(DENIED)
            progress = await p.process(raw)
            if self.pending.get(token) is not p or monotonic() >= c.deadline:
                raise Forbidden(DENIED)
            if not c.finished:
                keep = True
                return progress, None
            if not c.subject or not (await asyncio.to_thread(self.gallery.get, c.subject)).admin:
                raise Forbidden(DENIED)
            if self.pending.get(token) is not p or monotonic() >= c.deadline:
                raise Forbidden(DENIED)
            return progress, c.subject
        finally:
            c.busy = False
            if not keep:
                self.cancel(token)
