import os
from time import perf_counter

import cv2
import numpy as np

from app.domain.faces import Face
from app.infrastructure.vision.images import decode, portrait
from app.infrastructure.vision.insight import align, detect, embed, expression, session
from app.infrastructure.vision.performance import AdaptiveResolution, threads
from app.infrastructure.vision.quality import landmarker, pose, quality

DETECTORS = {"light": "det_500m.onnx", "balanced": "det_2.5g.onnx", "top": "det_10g.onnx"}


def profile(latency, forced):
    if forced in DETECTORS:
        return forced
    if forced != "auto":
        raise ValueError("IRIS_PROFILE inválido")
    return "top" if latency < 0.008 else "balanced" if latency < 0.026 else "light"


class Engine:
    def __init__(self, path, gpu):
        cv2.setNumThreads(1)
        self.adaptive = AdaptiveResolution()
        blank = np.zeros((384, 384, 3), np.uint8)
        self.detector = session(path / DETECTORS["light"], gpu)

        def benchmark():
            return self.adaptive.calibrate(lambda size: list(detect(self.detector, blank, size)))

        latency = benchmark()
        self.tier = profile(latency, os.getenv("IRIS_PROFILE", "auto"))
        if self.tier != "light":
            self.detector = session(path / DETECTORS[self.tier], gpu)
            benchmark()
        self.encoder = session(path / "w600k_mbf.onnx", gpu)
        self.expressions = session(path / "expressions.onnx", gpu)
        self.extra = session(path / "w600k_r50.onnx", gpu) if self.tier == "top" else None
        self.marker = landmarker(path / "face_landmarker.task")
        self.benchmark = round(latency * 1000, 1)

    def info(self):
        return dict(
            profile=self.tier,
            provider=self.detector.get_providers()[0],
            resolution=self.adaptive.size,
            benchmarkMs=self.benchmark,
            threads=threads(),
        )

    def analyze(self, raw: bytes, mode: str) -> list[Face]:
        start = perf_counter()
        img = decode(raw)
        detections = list(
            detect(self.detector, img, 640 if mode == "image" else self.adaptive.size)
        )
        if not detections and mode == "image":
            detections = list(detect(self.detector, img, 320))
        scan = mode == "scan"
        faces = []
        for box, points, score in detections:
            if scan and len(detections) > 1:
                faces.append(Face(box, ()))
                continue
            aligned = align(img, points)
            angles = None
            q, warning = 0.0, ""
            if scan:
                angles = pose(self.marker, img, points)
                q, warning = quality(img, aligned, box, score, angles)
            vector = embed(self.encoder, aligned) if not warning else ()
            deep = embed(self.extra, aligned) if self.extra and vector else ()
            yaw, pitch, roll = angles or (0.0, 0.0, 0.0)
            faces.append(
                Face(
                    box,
                    vector,
                    yaw,
                    pitch,
                    roll,
                    q,
                    warning,
                    portrait(img, box) if vector and scan else b"",
                    deep,
                    expression=expression(self.expressions, aligned)
                    if vector and not scan
                    else None,
                )
            )
        if mode != "image":
            self.adaptive.update(perf_counter() - start)
        return faces
