"""Servidor de pruebas aislado. La cámara virtual repite una fotografía sin cambiar la pose."""

import os
import sys
from pathlib import Path
from tempfile import TemporaryDirectory
import uvicorn

if __name__ == "__main__":
    import cv2
    from app.bootstrap.factory import create

    with TemporaryDirectory(prefix="iris-e2e-") as tmp:
        seeded = "--expressions" in sys.argv
        port = 8766 if seeded else 8765
        os.environ.update(
            IRIS_DATA=tmp + "/data",
            IRIS_KEYS=tmp + "/keys",
            IRIS_PROFILE="light",
            IRIS_GPU="0",
            IRIS_ORIGINS=f"http://127.0.0.1:{port}",
            IRIS_HEARTBEAT="2",
        )
        a = cv2.imread("tests/images/astronaut.png")[20:220, 125:325]
        a = cv2.resize(a, (480, 480))
        app = create()
        if seeded:
            from app.domain.faces import Sample
            from app.infrastructure.vision.engine import Engine

            face = Engine(Path("models"), False).analyze(
                cv2.imencode(".jpg", a)[1].tobytes(), "scan"
            )[0]
            assert face.valid() and face.photo
            app.state.service.gallery.save("Ana", [Sample(-1, face)], None)
        else:
            with Path("tests/images/face.y4m").open("wb") as file:
                file.write(b"YUV4MPEG2 W480 H480 F10:1 Ip A1:1 C420jpeg\n")
                data = cv2.cvtColor(a, cv2.COLOR_BGR2YUV_I420).tobytes()
                for _ in range(10):
                    file.write(b"FRAME\n" + data)
        uvicorn.run(app, host="127.0.0.1", port=port, access_log=False, ws_max_queue=1)
