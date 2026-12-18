import json
from dataclasses import replace
from datetime import UTC, datetime
from pathlib import Path
from threading import RLock
from uuid import uuid4

import numpy as np
from alembic import command
from alembic.config import Config
from sqlalchemy import create_engine, delete, event, inspect, select, update
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from app.domain.errors import Conflict, KeyFailure, Missing, StorageFailure
from app.domain.faces import MODEL, Face, Person, Sample, combined
from app.infrastructure.persistence.models import Profile, Template
from app.infrastructure.security import Vault


def database(path: Path):
    path.parent.mkdir(parents=True, exist_ok=True)
    exists = path.exists()
    engine = create_engine("sqlite:///" + path.as_posix(), hide_parameters=True)

    @event.listens_for(engine, "connect")
    def secure(db, record):
        db.execute("PRAGMA foreign_keys=ON")
        db.execute("PRAGMA secure_delete=ON")

    with engine.begin() as conn:
        if exists and not {"people", "samples", "alembic_version"} <= set(
            inspect(conn).get_table_names()
        ):
            conn.close()
            engine.dispose()
            raise StorageFailure(
                "Esquema de SQLite inesperado. Revisa la ruta o restaura una copia."
            )
        config = Config()
        config.set_main_option("script_location", str(Path(__file__).with_name("migrations")))
        config.attributes["connection"] = conn
        command.upgrade(config, "head")
    return engine


def timestamp():
    return datetime.now(UTC).isoformat()


class Repository:
    def __init__(self, engine, vault: Vault):
        self.db = engine
        self.vault = vault
        self.lock = RLock()
        self.people: dict[str, Person] = {}
        with Session(engine) as db:
            for p in db.scalars(select(Profile).order_by(Profile.created)):
                self.people[p.id] = Person(
                    p.id,
                    vault.open(p.name, p.id + "name").decode(),
                    p.created,
                    p.updated,
                    vault.open(p.photo, p.id + "photo"),
                    [],
                    p.admin_grant is not None
                    and vault.open(p.admin_grant, p.id + "admin") == b"admin",
                    expressions=json.loads(vault.open(p.expressions, p.id + "expressions"))
                    if p.expressions is not None
                    else {},
                )
            for t in db.scalars(select(Template)):
                if t.model not in (MODEL, MODEL + "+r50@4c06341c"):
                    raise Conflict("Modelo incompatible con las muestras existentes.")
                raw = vault.open(t.embedding, t.person + t.id)
                if len(raw) != (4096 if t.model != MODEL else 2048):
                    raise KeyFailure()
                face = Face(
                    (0, 0, 0, 0),
                    tuple(map(float, np.frombuffer(raw[:2048], "<f4"))),
                    t.yaw,
                    t.pitch,
                    t.roll,
                    t.quality,
                    deep=tuple(map(float, np.frombuffer(raw[2048:], "<f4"))),
                )
                if not face.valid():
                    raise KeyFailure()
                self.people[t.person].samples.append(Sample(t.sector, face))
        self.reindex()

    def ping(self):
        with self.db.connect() as conn:
            conn.exec_driver_sql("SELECT id FROM people LIMIT 1")

    def reindex(self):
        self.matrix = np.asarray(
            [s.face.vector for p in self.people.values() for s in p.samples], dtype=np.float32
        )

        self.deep = np.asarray(
            [s.face.deep or (0.0,) * 512 for p in self.people.values() for s in p.samples],
            dtype=np.float32,
        )
        self.has_deep = np.asarray(
            [bool(s.face.deep) for p in self.people.values() for s in p.samples]
        )

    def compare(self, faces: list[Face]):
        with self.lock:
            rankings = []
            for f in faces:
                scores: list[tuple[float, str, str]] = []
                if f.valid() and self.people:
                    values = self.matrix @ np.asarray(f.vector, dtype=np.float32)
                    if f.deep:
                        enhanced = self.deep @ np.asarray(f.deep, dtype=np.float32)
                        values = np.where(self.has_deep, 0.3 * values + 0.7 * enhanced, values)
                    start = 0
                    for p in self.people.values():
                        end = start + len(p.samples)
                        best = sorted(map(float, values[start:end]), reverse=True)[:3]
                        scores.append((combined(best), p.id, p.name))
                        start = end
                rankings.append(sorted(scores, reverse=True)[:2])
            return rankings, set(self.people)

    def all(self):
        with self.lock:
            return list(reversed(self.people.values()))

    def get(self, id: str):
        with self.lock:
            if id not in self.people:
                raise Missing()
            return self.people[id]

    def save(self, name: str, samples: list[Sample], target: str | None):
        with self.lock:
            now = timestamp()
            id = target or str(uuid4())
            old = self.get(id) if target else None
            if not old and any(
                p.score(samples[0].face.vector) > 0.60 for p in self.people.values()
            ):
                raise Conflict("El rostro ya está registrado. Repite el escaneo desde Personas.")
            photo = max((s.face for s in samples if s.sector == -1), key=lambda f: f.quality).photo
            clean = [Sample(s.sector, replace(s.face, photo=b"")) for s in samples]
            person = Person(
                id,
                name,
                old.created if old else now,
                now,
                photo,
                clean,
                old.admin if old else False,
                expressions=old.expressions if old else {},
            )
            with Session(self.db) as db, db.begin():
                db.merge(
                    Profile(
                        id=id,
                        name=self.vault.seal(name.encode(), id + "name"),
                        photo=self.vault.seal(photo, id + "photo"),
                        created=person.created,
                        admin_grant=self.vault.seal(b"admin", id + "admin")
                        if person.admin
                        else None,
                        updated=now,
                    )
                )
                db.flush()
                if old:
                    db.execute(delete(Template).where(Template.person == id))
                for sample in samples:
                    sid = str(uuid4())
                    f = sample.face
                    raw = np.asarray(f.vector + f.deep, dtype="<f4").tobytes()
                    db.add(
                        Template(
                            id=sid,
                            person=id,
                            model=MODEL + "+r50@4c06341c" if f.deep else MODEL,
                            sector=sample.sector,
                            yaw=f.yaw,
                            pitch=f.pitch,
                            roll=f.roll,
                            quality=f.quality,
                            embedding=self.vault.seal(raw, id + sid),
                        )
                    )
            self.people[id] = person
            self.reindex()
            return person

    def edit(self, id: str, name: str, admin: bool | None):
        with self.lock:
            old = self.get(id)
            person = replace(
                old, name=name, admin=old.admin if admin is None else admin, updated=timestamp()
            )
            with Session(self.db) as db, db.begin():
                p = db.get_one(Profile, id)
                p.name = self.vault.seal(name.encode(), id + "name")
                if admin is not None:
                    p.admin_grant = self.vault.seal(b"admin", id + "admin") if admin else None
                p.updated = person.updated
            self.people[id] = person
            return person

    def record_expressions(self, observations: dict[str, str]) -> None:
        with self.lock:
            changes = {}
            for id, label in observations.items():
                # La ficha puede haberse eliminado después de comparar los vectores.
                if id in self.people:
                    counts = self.people[id].expressions.copy()
                    counts[label] = counts.get(label, 0) + 1
                    changes[id] = counts
            try:
                self._write_expressions(changes)
            except SQLAlchemyError as exc:
                # El canal de vídeo no pasa por el middleware de errores HTTP.
                raise StorageFailure(
                    "No se pudieron guardar las estadísticas de expresiones."
                ) from exc

    def reset_expressions(self, id: str) -> None:
        with self.lock:
            self.get(id)
            self._write_expressions({id: {}})

    def _write_expressions(self, changes: dict[str, dict[str, int]]) -> None:
        with Session(self.db) as db, db.begin():
            for id, counts in changes.items():
                data = (
                    self.vault.seal(json.dumps(counts).encode(), id + "expressions")
                    if counts
                    else None
                )
                db.execute(update(Profile).where(Profile.id == id).values(expressions=data))
        for id, counts in changes.items():
            self.people[id] = replace(self.people[id], expressions=counts)

    def delete(self, id: str):
        with self.lock:
            self.get(id)
            with Session(self.db) as db, db.begin():
                db.execute(delete(Profile).where(Profile.id == id))
            del self.people[id]
            self.reindex()
