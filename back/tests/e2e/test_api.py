from uuid import uuid4

import pytest
from conftest import complete
from fastapi.testclient import TestClient
from starlette.websockets import WebSocketDisconnect

from app.bootstrap.factory import create

PASSWORD = "test-" + str(uuid4())


def check(r, status, code):
    assert r.status_code == status and r.json()["code"] == code, r.text[:256]
    assert r.json()["detail"] and r.json()["requestId"]


def test_full_api(local, photos):
    app = create()
    with TestClient(app) as c:
        assert c.get("/api/health").json()["profile"] == "light"
        assert not c.get("/api/session").json()["configured"]
        check(c.get("/api/missing"), 404, "NO_ENCONTRADO")
        check(c.get("/api/people", headers={"origin": "http://otro"}), 403, "ACCESO_DENEGADO")
        for method, url in [
            ("POST", "scans"),
            ("POST", "recognize"),
            ("GET", "events"),
            ("DELETE", "session"),
            ("GET", "people"),
            ("POST", "people"),
            ("PATCH", "people/x"),
            ("GET", "people/x"),
            ("DELETE", "people/x"),
            ("DELETE", "people/x/expressions"),
            ("POST", "scans/x/frames"),
            ("GET", "scans/x"),
            ("DELETE", "scans/x"),
            ("POST", "scans/x/finish"),
        ]:
            check(c.request(method, "/api/" + url, json={}), 401, "ACCESO_REQUERIDO")
        with pytest.raises(WebSocketDisconnect), c.websocket_connect("/api/video"):
            pass
        check(c.post("/api/session", json={"password": "a"}), 422, "DATOS_INVALIDOS")
        info = {"password": PASSWORD, "setup": True}
        assert c.post("/api/session", json=info).status_code == 200
        assert PASSWORD not in (local / "keys/admin.hash").read_text()
        check(c.post("/api/session", json=info), 409, "CONFLICTO")
        check(c.get("/api/events", headers={"Last-Event-ID": "x"}), 422, "DATOS_INVALIDOS")
        check(c.post("/api/scans", json={"consent": False}), 403, "ACCESO_DENEGADO")
        check(c.post("/api/scans", json={"consent": True, "extra": 2}), 422, "DATOS_INVALIDOS")
        sid = c.post("/api/scans", json={"consent": True}).json()["id"]
        url = "/api/scans/" + sid
        assert c.get(url).json()["phase"] == "center"
        check(c.post(url + "/finish"), 409, "ESCANEO_INCOMPLETO")
        check(c.post("/api/people", json={"scan": sid, "name": "A"}), 409, "ESCANEO_INCOMPLETO")
        check(c.post(url + "/frames", content=b"bad"), 422, "IMAGEN_INVALIDA")
        a, b, both, blank = photos

        def frame(raw):
            return c.post(url + "/frames", content=raw).json()

        assert "Solo" in frame(both)["hint"]
        assert frame(blank)["count"] == 0
        assert frame(a)["phase"] == "move"
        assert "cambiado" in frame(b)["hint"]
        assert frame(a)["count"] == 1

        def identify(raw):
            return c.post("/api/recognize", content=raw).json()["faces"]

        unknown = identify(a)[0]
        assert not unknown["known"] and unknown["expression"] is None
        assert not identify(blank)
        assert len(identify(both)) == 2
        check(c.post("/api/recognize", content=bytes(8388609)), 413, "IMAGEN_GRANDE")
        # Aislar el recorrido angular de la prueba de persistencia. El embedding se ha extraído de una fotografía real.
        scan = app.state.service.sessions[sid].pipeline.scan
        complete(scan, scan.samples[0].face)
        assert frame(a)["phase"] == "done"
        assert c.post(url + "/finish").json()["photo"].startswith("data:image/jpeg")
        for name in (" ", "x" * 81):
            check(c.post("/api/people", json={"name": name, "scan": sid}), 422, "DATOS_INVALIDOS")
        p = c.post("/api/people", json={"name": "Ana", "scan": sid}).json()
        assert p["coverage"] == 16 and "vector" not in str(p)
        assert p["expressions"] == {}
        pair = identify(both)
        assert sorted(f["name"] for f in pair) == ["Ana", "Desconocido"]
        assert {f["name"]: f["expression"] for f in pair} == {"Ana": "happy", "Desconocido": None}
        assert c.get("/api/people?q=ana").json()["total"] == 1
        assert c.get("/api/people").json()["items"][0]["expressions"] == {"happy": 1}
        check(c.get("/api/people?page=0"), 422, "DATOS_INVALIDOS")
        person = "/api/people/" + p["id"]
        reset = person + "/expressions"
        check(c.delete("/api/people/bad/expressions"), 422, "DATOS_INVALIDOS")
        check(c.delete(reset, headers={"origin": "http://otro"}), 403, "ACCESO_DENEGADO")
        assert c.get(person).json()["samples"] == 17
        import sqlite3
        from contextlib import closing

        with closing(sqlite3.connect(local / "data" / "iris.sqlite")) as db:
            db.execute(
                "CREATE TRIGGER reject_update BEFORE UPDATE ON people BEGIN SELECT RAISE(ABORT,'test'); END;"
            )
            r = c.patch(person, json={"name": "Cambio"})
            check(r, 503, "BASE_DATOS_NO_DISPONIBLE")
            assert "integridad" in r.json()["detail"]
            assert c.get(person).json()["name"] == "Ana"
            check(c.delete(reset), 503, "BASE_DATOS_NO_DISPONIBLE")
            check(c.post("/api/recognize", content=a), 503, "BASE_DATOS_NO_DISPONIBLE")
            with c.websocket_connect("/api/video", headers={"origin": "http://testserver"}) as ws:
                ws.send_bytes(a)
                error = ws.receive_json()
                assert error["code"] == "BASE_DATOS_NO_DISPONIBLE" and error["status"] == 503
                assert "estadísticas" in error["detail"] and error["requestId"]
            assert c.get(person).json()["expressions"] == {"happy": 1}
            db.execute("DROP TRIGGER reject_update")
        assert c.patch(person, json={"name": "L" * 80}).json()["name"] == "L" * 80
        with c.websocket_connect("/api/video", headers={"origin": "http://testserver"}) as ws:
            ws.send_text("bad")
            assert ws.receive_json()["code"] == "DATOS_INVALIDOS"
            ws.send_bytes(bytes(8388609))
            assert ws.receive_json()["code"] == "IMAGEN_GRANDE"
            ws.send_bytes(both)
            assert len(ws.receive_json()["faces"]) == 2
            ws.send_bytes(blank)
            assert "faces" in ws.receive_json()
        assert c.get(person).json()["expressions"] == {"happy": 2}
        assert c.delete(reset).status_code == 204
        assert c.delete(reset).status_code == 204
        assert c.get(person).json()["expressions"] == {}
        assert identify(a)[0]["expression"] == "happy"
        assert c.get(person).json()["expressions"] == {"happy": 1}
        sid = c.post("/api/scans", json={"consent": True, "target": p["id"]}).json()["id"]
        url = "/api/scans/" + sid
        check(c.post(url + "/frames", content=b), 409, "ROSTRO_DISTINTO")
        assert c.delete(url).status_code == 204
        check(c.get(url), 404, "NO_ENCONTRADO")
        assert c.delete(person).status_code == 204
        check(c.delete(reset), 404, "NO_ENCONTRADO")
        assert not identify(a)[0]["known"]
        for method in ("get", "delete", "patch"):
            check(c.request(method, person, json={"name": "Ana"}), 404, "NO_ENCONTRADO")
        assert c.delete("/api/session").status_code == 204
        check(c.post("/api/session", json={"password": "wrong" + PASSWORD}), 403, "ACCESO_DENEGADO")
        assert c.post("/api/session", json={"password": PASSWORD}).status_code == 200
        assert c.get("/api/people").json()["total"] == 0
