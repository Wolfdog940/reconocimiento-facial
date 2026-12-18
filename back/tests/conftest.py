from dataclasses import replace
from math import cos, sin, tau
from pathlib import Path

import cv2
import numpy as np
import pytest

from app.domain.faces import SECTORS, Face, Scan


@pytest.fixture
def face():
    return Face((0.2, 0.2, 0.4, 0.5), (1.0,) + (0.0,) * 511, quality=0.9, photo=b"jpeg")


def complete(scan: Scan, face):
    scan.accept([face])
    for i in reversed(range(SECTORS)):
        a = tau * i / SECTORS
        scan.accept([replace(face, yaw=face.yaw - 18 * sin(a), pitch=face.pitch + 14 * cos(a))])
    scan.validate()


@pytest.fixture
def photos():
    a = cv2.imread("tests/images/astronaut.png")[20:220, 125:325]
    a = cv2.resize(a, (480, 480))
    b = cv2.imread("tests/images/grace.jpg")
    both = np.hstack((a, cv2.resize(b, (400, 480))))
    return [cv2.imencode(".jpg", img)[1].tobytes() for img in (a, b, both, np.zeros_like(a))]


@pytest.fixture
def local(tmp_path, monkeypatch):
    monkeypatch.setenv("IRIS_DATA", str(tmp_path / "data"))
    monkeypatch.setenv("IRIS_KEYS", str(tmp_path / "keys"))
    monkeypatch.setenv("IRIS_ORIGINS", "http://testserver")
    monkeypatch.setenv("IRIS_PROFILE", "light")
    return Path(tmp_path)
