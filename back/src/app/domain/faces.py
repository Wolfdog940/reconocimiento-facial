from dataclasses import dataclass, field
from math import atan2, degrees, hypot, isfinite, sumprod
from statistics import mean
from uuid import uuid4

from app.domain.errors import Incomplete, WrongFace

MODEL = "buffalo_s/w600k_mbf@9cc6e4a7"
SECTORS = 16
Vector = tuple[float, ...]
Box = tuple[float, float, float, float]


@dataclass(frozen=True)
class Face:
    box: Box
    vector: Vector
    yaw: float = 0
    pitch: float = 0
    roll: float = 0
    quality: float = 0
    warning: str = ""
    photo: bytes = b""
    deep: Vector = ()
    expression: str | None = None

    def valid(self):
        return (
            len(self.vector) == 512
            and (
                not self.deep
                or (len(self.deep) == 512 and abs(sumprod(self.deep, self.deep) - 1) < 0.002)
            )
            and abs(sumprod(self.vector, self.vector) - 1) < 0.002
            and all(isfinite(x) for x in (self.yaw, self.pitch, self.roll, self.quality))
            and 0 <= self.quality <= 1
        )


@dataclass(frozen=True)
class Sample:
    sector: int
    face: Face


@dataclass(frozen=True)
class Person:
    id: str
    name: str
    created: str
    updated: str
    photo: bytes
    samples: list[Sample]
    admin: bool = False
    expressions: dict[str, int] = field(default_factory=dict)

    def score(self, vector: Vector) -> float:
        return combined(
            sorted((sumprod(s.face.vector, vector) for s in self.samples), reverse=True)[:3]
        )


def combined(best: list[float]) -> float:
    return min(1.0, 0.6 * best[0] + 0.4 * mean(best))


@dataclass
class Scan:
    owner: str
    target: str | None = None
    id: str = field(default_factory=lambda: str(uuid4()))
    samples: list[Sample] = field(default_factory=list)
    hint: str = "Coloca tu cara dentro del círculo"
    active: int | None = None
    angle: float | None = None
    pose: tuple[float, ...] | None = None

    def covered(self) -> list[int]:
        return sorted(
            i
            for i in range(SECTORS)
            if sum(s.face.quality for s in self.samples if s.sector == i) >= 0.72
        )

    @property
    def ready(self):
        return len(self.covered()) == SECTORS

    @property
    def front(self):
        return sum(s.face.quality for s in self.samples if s.sector == -1) >= 0.78

    def snapshot(self):
        return dict(
            id=self.id,
            phase="done" if self.ready else "move" if self.front else "center",
            hint=self.hint,
            active=self.active,
            angle=self.angle,
            pose=self.pose,
            covered=self.covered(),
            total=SECTORS,
            count=len(self.samples),
        )

    def representative(self):
        return max((s.face for s in self.samples if s.sector == -1), key=lambda f: f.quality).photo

    def validate(self):
        if not self.ready or not self.front:
            raise Incomplete()
        anchor = self.samples[0].face.vector
        if any(
            not s.face.valid() or s.face.quality < 0.55 or sumprod(anchor, s.face.vector) < 0.38
            for s in self.samples
        ):
            raise WrongFace()

    def accept(self, faces: list[Face]):
        if self.ready:
            return
        self.active = self.angle = self.pose = None
        if len(faces) != 1:
            self.hint = (
                "Solo debe aparecer una cara" if faces else "Coloca tu cara dentro del círculo"
            )
            return
        f = faces[0]
        self.pose = (f.yaw, f.pitch, f.roll)
        if f.warning or not f.valid() or f.quality < 0.55:
            self.hint = (
                f.warning or "La calidad facial es insuficiente. Mejora la luz y mira a la cámara."
            )
            return
        if abs(f.roll) > 20:
            self.hint = "Endereza la cabeza sin inclinarla hacia los hombros"
            return
        if self.samples and sumprod(f.vector, self.samples[0].face.vector) < 0.38:
            self.hint = "El rostro ha cambiado. Vuelve a colocar el rostro inicial."
            return
        sector = -1
        if not self.front:
            if abs(f.yaw) > 10 or abs(f.pitch) > 12 or abs(f.roll) > 10:
                self.hint = "Mira de frente a la cámara"
                return
        else:
            anchor = self.samples[0].face
            x, y = -(f.yaw - anchor.yaw) / 18, (f.pitch - anchor.pitch) / 14
            radius = hypot(x, y)
            if radius < 0.62:
                self.hint = "Gira un poco más hacia una marca gris"
                return
            self.angle = degrees(atan2(x, y)) % 360
            sector = round(self.angle * SECTORS / 360) % SECTORS
            self.active = sector
            if radius > 2.05 or abs(f.yaw) > 39 or abs(f.pitch) > 32:
                self.hint = "Reduce el giro y mantén la cara visible"
                return
            if sector in self.covered():
                self.hint = "Continúa hacia las marcas grises"
                return
        same = [s.face for s in self.samples if s.sector == sector]
        if any(
            sumprod(v.vector, f.vector) > 0.992 and hypot(v.yaw - f.yaw, v.pitch - f.pitch) < 1.5
            for v in same
        ):
            self.hint = "Varía ligeramente el ángulo para mejorar la muestra"
            return
        self.samples.append(Sample(sector, f))
        self.hint = (
            "Escaneo facial completado"
            if self.ready
            else "Mueve lentamente la cabeza formando un círculo"
            if self.front
            else "Mantén la mirada al frente"
        )
