from math import atan2, degrees, hypot

import cv2
import mediapipe as mp
import numpy as np


def landmarker(path):
    vision = mp.tasks.vision
    return vision.FaceLandmarker.create_from_options(
        vision.FaceLandmarkerOptions(
            base_options=mp.tasks.BaseOptions(model_asset_path=str(path)),
            output_facial_transformation_matrixes=True,
            num_faces=2,
            min_face_detection_confidence=0.55,
            min_face_presence_confidence=0.65,
        )
    )


def pose(marker, img, points):
    h, w = img.shape[:2]
    result = marker.detect(
        mp.Image(image_format=mp.ImageFormat.SRGB, data=cv2.cvtColor(img, cv2.COLOR_BGR2RGB))
    )
    if len(result.face_landmarks) != 1:
        return None
    mesh = result.face_landmarks[0]
    if any(not (0 < p.x < 1 and 0 < p.y < 1) for p in mesh):
        return None
    observed = np.array([(mesh[i].x * w, mesh[i].y * h) for i in [468, 473, 1, 61, 291]])
    # Desacuerdo entre detectores como indicio de oclusión o puntos mal localizados.
    if np.max(np.linalg.norm(observed - points, axis=1)) > 0.5 * np.linalg.norm(
        points[1] - points[0]
    ):
        return None
    r = result.facial_transformation_matrixes[0]
    yaw = atan2(r[0, 2], r[2, 2])
    pitch = atan2(r[1, 2], hypot(r[0, 2], r[2, 2]))
    roll = atan2(r[1, 0], r[1, 1])
    return tuple(map(degrees, (yaw, pitch, roll)))


def quality(img, aligned, box, score, angles):
    x, y, w, h = box
    rows, cols = img.shape[:2]
    if abs(x + w / 2 - 0.5) > 0.14 or abs(y + h / 2 - 0.5) > 0.15:
        return 0.0, "Centra la cara dentro del círculo"
    if w * cols < 112 or h < 0.33:
        return 0.0, "Acércate un poco a la cámara"
    if h > 0.82 or w > 0.78:
        return 0.0, "Aléjate un poco de la cámara"
    if aligned is None or angles is None or score < 0.65:
        return 0.0, "Deja visibles los ojos, la nariz y la boca"
    gray = cv2.cvtColor(aligned, cv2.COLOR_BGR2GRAY)[22:98, 14:98]
    light = float(gray.mean())
    if light < 50:
        return 0.0, "Hay poca luz. Ilumina tu cara de frente"
    if light > 218 or (gray > 249).mean() > 0.24:
        return 0.0, "Hay demasiada luz. Evita los reflejos"
    sharp = float(cv2.Laplacian(gray, cv2.CV_32F).var())
    if sharp < 28 or gray.std() < 16:
        return 0.0, "Imagen borrosa. Mantén la cabeza quieta un instante"
    for patch in (gray[18:40, 9:39], gray[18:40, 45:75], gray[44:75, 22:62]):
        if patch.std() < 7:
            return 0.0, "Retira lo que cubre los ojos o la boca"
    return round(
        0.35 * score
        + 0.35 * min(1, sharp / 140)
        + 0.20 * (1 - abs(light - 135) / 135)
        + 0.1 * min(1, w * cols / 210),
        4,
    ), ""
