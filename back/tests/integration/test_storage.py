import sqlite3
from contextlib import closing
from dataclasses import replace
from pathlib import Path

import pytest
from alembic import command
from alembic.config import Config
from conftest import complete
from sqlalchemy.exc import IntegrityError

from app.domain.errors import KeyFailure, Missing, StorageFailure
from app.domain.faces import Sample, Scan
from app.infrastructure.persistence.repository import Repository, database
from app.infrastructure.security import Vault


def test_upgrade_preserves_existing_profile(local, face):
    path = local / "existing.sqlite"
    vault = Vault(local / "keys")
    db = database(path)
    repo = Repository(db, vault)
    p = repo.save("Ana", [Sample(-1, face)], None)
    repo.edit(p.id, p.name, True)
    config = Config()
    config.set_main_option(
        "script_location", str(Path("src/app/infrastructure/persistence/migrations"))
    )
    with db.begin() as conn:
        config.attributes["connection"] = conn
        command.downgrade(config, "0002")
        assert conn.exec_driver_sql("SELECT version_num FROM alembic_version").scalar() == "0002"
    db.dispose()

    db = database(path)
    repo = Repository(db, vault)
    migrated = repo.get(p.id)
    assert migrated.admin and migrated.name == p.name and migrated.photo == p.photo
    assert migrated.expressions == {} and migrated.score(face.vector) == 1
    repo.record_expressions({p.id: "happy"})
    assert Repository(db, vault).get(p.id).expressions == {"happy": 1}
    db.dispose()


def test_expressions_persist_by_identity(local, face):
    from app.application.pipelines import RecognitionPipeline
    from app.domain.tracking import Match

    path = local / "history.sqlite"
    vault = Vault(local / "keys")
    db = database(path)
    repo = Repository(db, vault)
    other = replace(face, vector=tuple(reversed(face.vector)))
    a = repo.save("Ana", [Sample(-1, face)], None)
    b = repo.save("Ana", [Sample(-1, other)], None)
    live = RecognitionPipeline(None, repo, 0.48, live=True)
    matches = [
        Match(a.id, a.name, 0.7, "sad"),
        Match(a.id, a.name, 0.9, "happy"),
        Match(None, "Desconocido", 0.1, "disgust"),
        Match(b.id, b.name, 0.8, None),
    ]
    live.record(matches, 0)
    live.record(matches, 0.999)
    live.record([matches[0], Match(b.id, b.name, 0.9, "neutral")], 1)
    assert repo.get(a.id).expressions == {"happy": 1, "sad": 1}
    assert repo.get(b.id).expressions == {"neutral": 1}
    repo.edit(a.id, "Eva", True)
    repo.save("Eva", a.samples, a.id)
    db.dispose()
    assert b"happy" not in path.read_bytes()
    db = database(path)
    repo = Repository(db, vault)
    assert repo.get(a.id).expressions == {"happy": 1, "sad": 1}
    repo.reset_expressions(a.id)
    reopened = Repository(db, vault)
    assert reopened.get(a.id).expressions == {}
    assert reopened.get(a.id).name == "Eva" and reopened.get(a.id).admin
    assert reopened.get(b.id).expressions == {"neutral": 1}
    repo.delete(b.id)
    repo.record_expressions({b.id: "angry"})
    assert len(Repository(db, vault).all()) == 1
    db.dispose()


def test_rotation_atomicity_and_cascade(local, face):
    path = local / "people.db"
    keys = local / "keys"
    v = Vault(keys)
    data = v.seal(b"prueba", "a")
    v.rotate()
    assert v.open(data, "a") == b"prueba"
    with pytest.raises(KeyFailure):
        v.open(data, "b")
    with pytest.raises(KeyFailure):
        Vault(local / "missing", True)
    db = database(path)
    repo = Repository(db, v)
    scan = Scan("test")
    enhanced = replace(face, deep=face.vector)
    complete(scan, enhanced)
    p = repo.save("Anastasia", scan.samples, None)
    from app.domain.errors import Conflict

    with pytest.raises(Conflict):
        repo.save("Duplicado", scan.samples, None)
    db.dispose()
    assert b"Anastasia" not in path.read_bytes()
    db = database(path)
    repo = Repository(db, Vault(keys, True))
    assert repo.get(p.id).name == p.name
    assert repo.compare([face, enhanced])[0][1][0][0] == 1
    with pytest.raises(IntegrityError):
        repo.save("Cambio", scan.samples + [Sample(40, face)], p.id)
    assert Repository(db, v).get(p.id).name == p.name
    assert repo.save("Cambio", scan.samples, p.id).name == "Cambio"
    assert not repo.get(p.id).admin
    assert repo.edit(p.id, "Ana", True).admin
    assert repo.save("Ana", scan.samples, p.id).admin
    assert Repository(db, v).get(p.id).admin
    assert not repo.edit(p.id, "Ana", False).admin
    assert not Repository(db, v).get(p.id).admin
    repo.delete(p.id)
    with pytest.raises(Missing):
        repo.get(p.id)
    with db.connect() as c:
        assert c.exec_driver_sql("SELECT count(*) FROM samples").scalar() == 0
    db.dispose()


def test_unknown_schema(local):
    path = local / "other.db"
    with closing(sqlite3.connect(path)) as db:
        db.execute("create table original (a int)")
    with pytest.raises(StorageFailure):
        database(path)
    with closing(sqlite3.connect(path)) as db:
        assert db.execute("select * from original").fetchall() == []
