import logging
from pathlib import Path

import cv2
import numpy as np
import onnxruntime as ort

from app.infrastructure.vision.performance import threads

REFERENCE = np.array(
    [
        [38.2946, 51.6963],
        [73.5318, 51.5014],
        [56.0252, 71.7366],
        [41.5493, 92.3655],
        [70.7299, 92.2041],
    ],
    dtype=np.float32,
)


def session(path: Path, gpu: bool):
    options = ort.SessionOptions()
    options.intra_op_num_threads = threads()
    # Cada modelo tiene su propio grupo de hilos de CPU. Los inactivos
    # deben dormir mientras se ejecutan los demás, también al caer de CUDA a CPU.
    options.add_session_config_entry("session.intra_op.allow_spinning", "0")
    options.log_severity_level = 3
    providers = ["CPUExecutionProvider"]
    if gpu and "CUDAExecutionProvider" in ort.get_available_providers():
        try:
            ort.preload_dlls()
            return ort.InferenceSession(
                str(path), options, providers=["CUDAExecutionProvider", *providers]
            )
        except (OSError, RuntimeError, ValueError) as exc:
            logging.warning("CUDA no disponible (%s). Usando CPU.", type(exc).__name__)
    return ort.InferenceSession(str(path), options, providers=providers)


def forward(model, img, scale):
    blob = cv2.dnn.blobFromImage(img, scale, mean=(127.5,) * 3, swapRB=True)
    return model.run(None, {model.get_inputs()[0].name: blob})


def detect(model, img, size):
    h, w = img.shape[:2]
    scale = size / max(h, w)
    a, b = max(1, int(w * scale)), max(1, int(h * scale))
    canvas = np.zeros((size, size, 3), np.uint8)
    canvas[:b, :a] = cv2.resize(img, (a, b))
    outputs = forward(model, canvas, 1 / 128)
    boxes, points, scores = [], [], []
    for k, stride in enumerate((8, 16, 32)):
        score = outputs[k].reshape(-1)
        ids = np.flatnonzero(score >= 0.55)
        cells = ids // 2
        centers = np.stack([cells % (size // stride), cells // (size // stride)], axis=1) * stride
        d = outputs[k + 3][ids] * stride
        landmarks = outputs[k + 6][ids].reshape(-1, 5, 2) * stride
        for rect, pts, confidence in zip(
            np.c_[centers - d[:, :2], centers + d[:, 2:]] / scale,
            (centers[:, None] + landmarks) / scale,
            score[ids],
        ):
            x, y, x2, y2 = np.clip(rect, 0, [w, h, w, h])
            if min(x2 - x, y2 - y) < 2:
                continue
            boxes.append([float(x), float(y), float(x2 - x), float(y2 - y)])
            scores.append(float(confidence))
            points.append(pts.astype(np.float32))
    for idx in cv2.dnn.NMSBoxes(boxes, scores, 0.54, 0.4):
        x, y, bw, bh = boxes[idx]
        yield (x / w, y / h, bw / w, bh / h), points[idx], scores[idx]


def align(img, points):
    mat, _ = cv2.estimateAffinePartial2D(points, REFERENCE, method=cv2.LMEDS)
    if mat is None:
        return None
    return cv2.warpAffine(img, mat, (112, 112))


def expression(model, aligned):
    # Orden de salida de Progressive Teacher (OpenCV Zoo, julio de 2022).
    labels = ("angry", "disgust", "fearful", "happy", "neutral", "sad", "surprised")
    scores = forward(model, aligned, 1 / 127.5)[0].ravel()
    if not np.isfinite(scores).all():
        return None
    return labels[int(scores.argmax())]


def embed(model, aligned):
    if aligned is None:
        return ()
    vector = forward(model, aligned, 1 / 127.5)[0].ravel()
    norm = np.linalg.norm(vector)
    if norm < 1e-6 or not np.isfinite(norm):
        return ()
    return tuple(map(float, vector / norm))
