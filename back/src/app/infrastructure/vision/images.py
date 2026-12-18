from io import BytesIO

import cv2
import numpy as np
from PIL import Image, ImageOps

from app.domain.errors import BadImage, Large


def decode(raw: bytes):
    if len(raw) > 8 * 1024**2:
        raise Large()
    try:
        with Image.open(BytesIO(raw), formats=["JPEG", "PNG", "WEBP"]) as image:
            if image.width * image.height > 16_000_000:
                raise Large()
            if min(image.size) < 32 or getattr(image, "is_animated", False):
                raise BadImage()
            rgb = ImageOps.exif_transpose(image).convert("RGB")
            return cv2.cvtColor(np.asarray(rgb), cv2.COLOR_RGB2BGR)
    except Image.DecompressionBombError as e:
        raise Large() from e
    except (OSError, ValueError, SyntaxError) as e:
        raise BadImage() from e


def portrait(img, box):
    h, w = img.shape[:2]
    x, y, a, b = box
    cx, cy = int(w * (x + a / 2)), int(h * (y + b / 2))
    r = int(max(a * w, b * h) * 0.74)
    crop = img[max(0, cy - r) : cy + r, max(0, cx - r) : cx + r]
    return cv2.imencode(".jpg", cv2.resize(crop, (240, 240)), [cv2.IMWRITE_JPEG_QUALITY, 90])[
        1
    ].tobytes()
