import asyncio
from dataclasses import replace
from uuid import uuid4

import pytest
from conftest import complete
from fastapi.testclient import TestClient

from app.application.face_access import FaceAccess
from app.bootstrap.factory import create
from app.domain.errors import Busy, Forbidden, Missing
from app.domain.faces import Scan
from app.infrastructure.persistence.repository import Repository, database
from app.infrastructure.security import Vault


def test_login(local, photos):
    app = create()
    flow = app.state.service.face_access
    password = str(uuid4())
    path = "/api/session/face"
    a, b, both, blank = photos
    with TestClient(app) as c:

        def start(consent=True):
            return c.post(path, json={"consent": consent})

        def send(raw):
            return c.post(path + "/frames", content=raw)

        assert not c.get("/api/session").json()["faceAvailable"]
        assert start().status_code == 403
        assert c.post("/api/session", json={"password": password, "setup": True}).is_success
        owner = c.cookies["iris"]
        sid = c.post("/api/scans", json={"consent": True}).json()["id"]
        assert c.post(f"/api/scans/{sid}/frames", content=a).json()["count"] == 1
        scan = app.state.service.sessions[sid].pipeline.scan
        real = scan.samples[0].face
        complete(scan, real)
        p = c.post("/api/people", json={"scan": sid, "name": "Ana"}).json()
        assert not p["admin"]
        url = "/api/people/" + p["id"]
        assert c.patch(url, json={"name": "A", "admin": True}).status_code == 422
        assert (
            c.patch(url, json={"name": "A", "admin": True, "password": str(uuid4())}).status_code
            == 403
        )
        assert c.get(url).json() == p

        def role(admin):
            return c.patch(url, json={"name": "Ana", "admin": admin, "password": password})

        assert role(True).json()["admin"]
        assert c.patch(url, json={"name": "A"}).json()["admin"]
        assert c.delete("/api/session").is_success
        assert role(False).status_code == 401
        assert start(False).status_code == 403
        assert start().json()["step"] == 0
        assert send(blank).json()["step"] == 0
        assert send(both).status_code == 403
        assert send(a).status_code == 404
        assert start().is_success
        assert c.delete(path).status_code == 204
        assert send(a).status_code == 404
        assert start().is_success
        assert send(a).json()["step"] == 1
        assert send(a).json()["step"] == 1
        assert c.get("/api/people").status_code == 401
        # Aislamos solo las orientaciones intermedias. Ambas verificaciones frontales usan JPEG real.
        token = c.cookies["iris_face"]
        pipe = flow.pending[token]
        for direction in (pipe.challenge.direction, 0, -pipe.challenge.direction):
            pipe.consume([replace(real, yaw=real.yaw + 16 * direction)])
        assert send(a).json()["authenticated"]
        assert token not in flow.pending
        assert send(a).status_code == 404
        assert c.get("/api/people").is_success
        face_token = c.cookies["iris"]
        assert face_token != owner
        c.cookies.clear()
        assert c.post("/api/session", json={"password": password}).is_success
        assert not role(False).json()["admin"]
        c.cookies.clear()
        assert c.get("/api/people", headers={"cookie": "iris=" + face_token}).status_code == 401
        assert not c.get("/api/session").json()["faceAvailable"]
        assert c.post("/api/session", json={"password": password}).is_success


def test_challenge_and_limits(local, face):
    repo = Repository(database(local / "roles.sqlite"), Vault(local / "keys"))
    scan = Scan("test")
    complete(scan, face)
    p = repo.save("A", scan.samples, None)
    other = replace(face, vector=(0.0, 1.0) + (0.0,) * 510)
    scan = Scan("second")
    complete(scan, other)
    q = repo.save("B", scan.samples, None)
    repo.edit(q.id, "B", True)

    async def run():
        flow = FaceAccess(None, repo, 0.48)
        key, _ = await flow.start(True)
        pipe = flow.pending[key]
        with pytest.raises(Forbidden):
            pipe.consume([face])
        repo.edit(p.id, "A", True)
        assert all(person.admin for person in repo.all())
        assert pipe.consume([replace(face, warning="Luz")])["hint"] == "Luz"
        assert pipe.consume([replace(face, yaw=15)])["step"] == 0
        assert pipe.consume([face])["step"] == 1
        with pytest.raises(Forbidden):
            pipe.consume([other])
        pipe.challenge.busy = True
        with pytest.raises(Busy):
            await flow.verify(key, b"")
        pipe.challenge.busy = False
        pipe.challenge.frames = 180
        with pytest.raises(Forbidden):
            await flow.verify(key, b"")
        key, _ = await flow.start(True)
        flow.pending[key].challenge.deadline = 0
        with pytest.raises(Missing):
            await flow.verify(key, b"")
        for _ in range(3):
            await flow.start(True)
        with pytest.raises(Busy):
            await flow.start(True)

    asyncio.run(run())
    repo.db.dispose()
