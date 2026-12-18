import asyncio
from pathlib import Path
from time import perf_counter

import cv2
import numpy as np
import pytest

from app.domain.errors import BadImage, Busy, Large, Unavailable
from app.infrastructure.vision.engine import profile
from app.infrastructure.vision.images import decode
from app.infrastructure.vision.performance import AdaptiveResolution
from app.infrastructure.vision.quality import quality
from app.infrastructure.vision.worker import Worker, analyze, load


def test_adaptation():
    assert [profile(t, "auto") for t in [0.005, 0.018, 0.04]] == ["top", "balanced", "light"]
    with pytest.raises(ValueError):
        profile(0.01, "extreme")
    controller = AdaptiveResolution()
    for _ in range(32):
        controller.update(0.01)
    assert controller.size == 640
    for _ in range(64):
        controller.update(0.4)
    assert controller.size == 320


@pytest.mark.parametrize("tier", ["light", "balanced", "top"])
def test_profiles(tier, monkeypatch, photos):
    monkeypatch.setenv("IRIS_PROFILE", tier)
    start = perf_counter()
    info = load(Path("models"), False)
    assert info["profile"] == tier
    a, b, pair, blank = photos
    faces, meta = analyze(pair, "image")
    assert len(faces) == 2 and all(f.valid() for f in faces)
    assert all(f.expression for f in faces)
    assert bool(faces[0].deep) == (tier == "top")
    print("perfil", info, "arranque y foto", perf_counter() - start)
    if tier == "light":
        assert len(analyze(pair, "scan")[0]) == 2
        assert analyze(blank, "video")[0] == []
        for photo in [a, b]:
            face = analyze(photo, "scan")[0][0]
            assert face.valid() and face.quality >= 0.55 and face.photo
            assert face.expression is None
        assert analyze(Path("tests/images/astronaut.png").read_bytes(), "scan")[0][0].warning
        times = []
        for _ in range(8):
            start = perf_counter()
            assert len(analyze(pair, "video")[0]) == 2
            times.append(perf_counter() - start)
        print("dos caras mediana", np.median(times))


def test_quality(photos):
    a = decode(photos[0])
    crop = cv2.resize(a, (112, 112))

    def check(img=crop, box=(0.3, 0.25, 0.4, 0.5), angles=(0, 0, 0)):
        return quality(a, img, box, 0.9, angles)[1]

    assert "Centra" in check(box=(0.1, 0.1, 0.2, 0.3))
    assert "Acércate" in check(box=(0.4, 0.4, 0.2, 0.2))
    assert "Aléjate" in check(box=(0.05, 0.05, 0.9, 0.9))
    assert "visibles" in check(angles=None)
    assert "poca" in check(np.zeros_like(crop))
    assert "demasiada" in check(np.full_like(crop, 240))
    assert "borrosa" in check(np.full_like(crop, 120))
    crop[40:62, 23:53] = 120
    assert "Retira" in check()
    with pytest.raises(BadImage):
        decode(b"x")
    with pytest.raises(BadImage):
        decode(cv2.imencode(".png", crop[:10])[1].tobytes())
    with pytest.raises(Large):
        decode(bytes(8388609))


def test_worker_limits(tmp_path):
    async def run():
        worker = Worker(tmp_path, False)
        with pytest.raises(Unavailable):
            await worker.start()
        with pytest.raises(Unavailable):
            await worker.analyze(b"", "scan")
        with pytest.raises(Unavailable):
            worker.status()
        worker.provider = {"profile": "light"}
        for _ in range(3):
            await worker.slots.acquire()
        with pytest.raises(Busy):
            await worker.analyze(b"", "scan")
        await worker.close()

    asyncio.run(run())
