import sqlite3
from contextlib import closing
from dataclasses import replace

import pytest
from conftest import complete
from sqlalchemy.exc import IntegrityError

from app.domain.errors import KeyFailure, Missing, StorageFailure
from app.domain.faces import Sample, Scan
from app.infrastructure.persistence.repository import Repository, database
from app.infrastructure.security import Vault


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
