from dataclasses import replace

import pytest
from conftest import complete

from app.domain.errors import Incomplete, WrongFace
from app.domain.faces import Sample, Scan
from app.domain.tracking import Match, Tracker


def test_quality_pose_and_identity(face):
    scan = Scan("a")
    for frames, msg in [
        ([], "Coloca"),
        ([face, face], "Solo"),
        ([replace(face, quality=0.4)], "calidad"),
        ([replace(face, roll=24)], "Endereza"),
        ([replace(face, yaw=15)], "frente"),
        ([replace(face, vector=())], "calidad"),
    ]:
        scan.accept(frames)
        assert not scan.samples and msg in scan.hint
    scan.accept([replace(face, quality=0.6)])
    assert not scan.front
    scan.accept([face])
    assert len(scan.samples) == 1 and "Varía" in scan.hint
    scan.accept([replace(face, yaw=2)])
    assert scan.front
    with pytest.raises(Incomplete):
        scan.validate()
    for f, msg in [
        (face, "Gira"),
        (replace(face, pitch=40), "Reduce"),
        (replace(face, vector=tuple(reversed(face.vector))), "cambiado"),
    ]:
        scan.accept([f])
        assert msg in scan.hint and not scan.covered()
    right = replace(face, yaw=-18, quality=0.6)
    scan.accept([right])
    assert scan.active == 4 and not scan.covered()
    scan.accept([replace(right, yaw=-20)])
    assert scan.covered() == [4]
    scan.accept([right])
    assert "grises" in scan.hint
    assert scan.snapshot()["phase"] == "move"


def test_circle_any_order(face):
    scan = Scan("a")
    complete(scan, face)
    assert scan.snapshot()["phase"] == "done"
    scan.accept([])
    assert len(scan.samples) == 17 and scan.ready
    scan.samples.append(Sample(0, replace(face, vector=())))
    with pytest.raises(WrongFace):
        scan.validate()


def test_tracks(face):
    t = Tracker()
    a = Match("a", "Ana", 0.8)
    u = Match(None, "Desconocido", 0.2)
    other = replace(face, box=(0.65, 0.2, 0.2, 0.4), vector=tuple(reversed(face.vector)))
    assert t.update([face, other], [a, u], 0, {"a"})[0]["known"]
    assert t.update([other, face], [u, u], 0.1, {"a"})[0]["name"] == "Ana"
    assert not t.update([face], [u], 0.2, {"a"})[0]["known"]
    assert t.update([], [], 1.0, {"a"}) == []
    assert t.update([face], [a], 2.0, {"a"})[0]["track"] == 3
    assert t.update([], [], 2.1, set()) == []
