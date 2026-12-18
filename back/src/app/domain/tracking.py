from dataclasses import dataclass
from math import hypot, sumprod

from app.domain.faces import Box, Face, Vector


@dataclass
class Match:
    person: str | None
    name: str
    score: float | None
    expression: str | None = None


@dataclass
class Track:
    id: int
    box: Box
    vector: Vector
    seen: float
    displayed: Match
    pending: str | None = None
    frames: int = 0


class Tracker:
    def __init__(self):
        self.items: dict[int, Track] = {}
        self.counter = 0

    def update(self, faces: list[Face], matches: list[Match], now: float, valid_ids: set[str]):
        self.items = {
            i: t
            for i, t in self.items.items()
            if now - t.seen < 0.7 and (not t.displayed.person or t.displayed.person in valid_ids)
        }
        candidates = []
        for i, t in self.items.items():
            for j, f in enumerate(faces):
                sim = sumprod(f.vector, t.vector)
                distance = hypot(f.box[0] - t.box[0], f.box[1] - t.box[1])
                if sim > 0.36 or (sim > 0.18 and distance < t.box[2] * 0.45):
                    candidates.append((sim - distance * 0.6, i, j))
        assigned: dict[int, int] = {}
        for _, i, j in sorted(candidates, reverse=True):
            if j not in assigned and i not in assigned.values():
                assigned[j] = i
        for j, (f, m) in enumerate(zip(faces, matches, strict=True)):
            if j not in assigned:
                self.counter += 1
                self.items[self.counter] = Track(self.counter, f.box, f.vector, now, m)
                continue
            t = self.items[assigned[j]]
            t.box = tuple(0.35 * a + 0.65 * b for a, b in zip(t.box, f.box))  # type: ignore[assignment]
            t.seen, t.vector = now, f.vector
            if t.displayed.person == m.person:
                t.displayed = m
                t.frames = 0
            else:
                t.frames = t.frames + 1 if t.pending == m.person else 1
                t.pending = m.person
                if t.frames >= 2:
                    t.displayed = m
                    t.frames = 0
        return [result(t.id, t.box, t.displayed) for t in self.items.values()]


def result(i: int, box: Box, m: Match):
    return dict(
        track=i,
        box=box,
        name=m.name,
        known=m.person is not None,
        score=round(m.score, 4) if m.score is not None else None,
        expression=m.expression,
    )
