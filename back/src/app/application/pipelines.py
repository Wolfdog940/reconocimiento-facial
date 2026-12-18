from abc import ABC, abstractmethod
from asyncio import to_thread
from time import monotonic
from typing import Generic, TypeVar

from app.application.ports import Gallery, Vision
from app.domain.errors import WrongFace
from app.domain.faces import Face, Person, Scan
from app.domain.tracking import Match, Tracker, result

T = TypeVar("T")


class FacePipeline(ABC, Generic[T]):
    """Plantilla común de análisis. El adaptador de visión se ejecuta en otro proceso."""

    def __init__(self, vision: Vision, gallery: Gallery):
        self.vision = vision
        self.gallery = gallery

    async def process(self, frame: bytes) -> T:
        faces = await self.vision.analyze(frame, self.mode)
        return await to_thread(self.consume, faces)

    @property
    @abstractmethod
    def mode(self) -> str: ...

    @abstractmethod
    def consume(self, faces: list[Face]) -> T: ...


class RecognitionPipeline(FacePipeline[list[dict]]):
    def __init__(self, vision: Vision, gallery: Gallery, threshold: float, live: bool = False):
        super().__init__(vision, gallery)
        self.threshold = threshold
        self.tracker = Tracker() if live else None
        self.last_sample: dict[str, float] = {}

    @property
    def mode(self):
        return "video" if self.tracker else "image"

    def consume(self, faces: list[Face]) -> list[dict]:
        rankings, ids = self.gallery.compare(faces)
        matches = []
        for face, ranking in zip(faces, rankings, strict=True):
            score = ranking[0][0] if ranking else None
            if (
                score is not None
                and score >= self.threshold
                and (len(ranking) < 2 or score - ranking[1][0] >= 0.035)
            ):
                matches.append(Match(ranking[0][1], ranking[0][2], score, face.expression))
            else:
                matches.append(Match(None, "Desconocido", score))
        now = monotonic()
        # Solo coincidencias del fotograma actual, nunca rastros retenidos en pantalla.
        self.record(matches, now)
        if self.tracker:
            return self.tracker.update(faces, matches, now, ids)
        return [result(i, f.box, m) for i, (f, m) in enumerate(zip(faces, matches, strict=True), 1)]

    def record(self, matches: list[Match], now: float) -> None:
        self.last_sample = {key: t for key, t in self.last_sample.items() if now - t < 1}
        observations: dict[str, str] = {}
        for match in sorted(matches, key=lambda m: m.score or 0, reverse=True):
            if match.person and match.expression and match.person not in self.last_sample:
                observations.setdefault(match.person, match.expression)
        if observations:
            self.gallery.record_expressions(observations)
            if self.tracker:
                self.last_sample.update(dict.fromkeys(observations, now))


class RegistrationPipeline(FacePipeline[dict]):
    mode = "scan"

    def __init__(self, vision: Vision, gallery: Gallery, scan: Scan):
        super().__init__(vision, gallery)
        self.scan = scan

    def consume(self, faces: list[Face]) -> dict:
        if (
            self.scan.target
            and len(faces) == 1
            and faces[0].valid()
            and self.gallery.get(self.scan.target).score(faces[0].vector) < 0.38
        ):
            raise WrongFace()
        self.scan.accept(faces)
        return self.scan.snapshot()

    async def save(self, name: str) -> Person:
        self.scan.validate()
        return await to_thread(self.gallery.save, name, self.scan.samples, self.scan.target)
