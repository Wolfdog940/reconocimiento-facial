from dataclasses import dataclass, field
from math import sumprod
from secrets import choice
from time import monotonic

from app.domain.errors import Forbidden
from app.domain.faces import Face, Vector

DENIED = "No se ha podido confirmar un rostro administrador. Utiliza la contraseña o vuelve a intentarlo."


@dataclass
class FaceChallenge:
    direction: int = field(default_factory=lambda: choice((-1, 1)))
    deadline: float = field(default_factory=lambda: monotonic() + 45)
    step: int = 0
    subject: str | None = None
    anchor: Vector = ()
    yaw: float = 0.0
    busy: bool = False
    frames: int = 0

    @property
    def target(self):
        return (0, self.direction, 0, -self.direction, 0)[self.step]

    @property
    def finished(self):
        return self.step == 5

    def progress(self, hint: str = ""):
        guide = {
            0: "Mira de frente a la cámara",
            1: "Gira ligeramente hacia tu izquierda",
            -1: "Gira ligeramente hacia tu derecha",
        }
        return dict(authenticated=False, step=self.step, total=5, hint=hint or guide[self.target])

    def advance(self, face: Face, person: str):
        if self.subject is None:
            if abs(face.yaw) > 10 or abs(face.pitch) > 14:
                return self.progress()
            self.subject = person
            self.anchor = face.vector
            self.yaw = face.yaw
        if person != self.subject or sumprod(self.anchor, face.vector) < 0.42:
            raise Forbidden(DENIED)
        delta = face.yaw - self.yaw
        if (self.target == 0 and abs(delta) <= 6) or (
            self.target and 12 <= self.target * delta <= 32
        ):
            self.step += 1
        return {} if self.finished else self.progress()
