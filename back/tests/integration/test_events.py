import asyncio
import json
from uuid import uuid4

from fastapi.testclient import TestClient

from app.bootstrap.factory import create


def test_heartbeat_and_errors(local):
    api = create()
    c = TestClient(api)
    c.post("/api/session", json={"setup": True, "password": str(uuid4())})
    assert c.post("/api/health").status_code == 405
    assert c.get("/api/health").json()["code"] == "MOTOR_NO_DISPONIBLE"

    async def listen():
        frames = []
        end = asyncio.Event()

        async def receive():
            await end.wait()
            return {"type": "http.disconnect"}

        async def send(message):
            frames.append(message)
            if message["type"] == "http.response.body":
                end.set()

        await asyncio.wait_for(
            api(
                {
                    "type": "http",
                    "method": "GET",
                    "path": "/api/events",
                    "scheme": "http",
                    "query_string": b"",
                    "headers": [
                        (b"host", b"testserver"),
                        (b"last-event-id", b"12"),
                        (b"cookie", ("iris=" + c.cookies["iris"]).encode()),
                    ],
                },
                receive,
                send,
            ),
            timeout=4,
        )
        assert b"text/event-stream" in dict(frames[0]["headers"])[b"content-type"]
        data = frames[1]["body"].decode()
        assert (
            "id: 13" in data
            and json.loads(data.split("data: ")[1])["code"] == "MOTOR_NO_DISPONIBLE"
        )

    asyncio.run(listen())
    for _ in range(5):
        assert c.post("/api/session", json={"password": str(uuid4())}).status_code == 403
    assert c.post("/api/session", json={"password": str(uuid4())}).status_code == 429
    assert c.delete("/api/scans/" + str(uuid4())).status_code == 404
    c.close()
    api.state.service.gallery.db.dispose()
