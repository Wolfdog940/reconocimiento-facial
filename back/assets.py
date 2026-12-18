"""Descarga explícita para investigación. No distribuye los modelos."""

import hashlib
import sys
import urllib.request
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile

ROOT = Path(__file__).parent
MODELS = ROOT / "models"
weights = {
    "det_500m.onnx": "5e4447f50245bbd7966bd6c0fa52938c61474a04ec7def48753668a9d8b4ea3a",
    "w600k_mbf.onnx": "9cc6e4a75f0e2bf0b1aed94578f144d15175f357bdc05e815e5c4a02b319eb4f",
}


def valid(path, sha):
    if not path.is_file():
        return False
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest() == sha


def download(url, path, sha):
    if valid(path, sha):
        return
    print("Descargando", path.name, flush=True)
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(".part")
    urllib.request.urlretrieve(url, tmp)
    if not valid(tmp, sha):
        raise ValueError(f"Hash inválido para {path.name}")
    tmp.replace(path)


if __name__ == "__main__":
    download(
        "https://media.githubusercontent.com/media/opencv/opencv_zoo/main/models/"
        "facial_expression_recognition/facial_expression_recognition_mobilefacenet_2022july.onnx",
        MODELS / "expressions.onnx",
        "4f61307602fc089ce20488a31d4e4614e3c9753a7d6c41578c854858b183e1a9",
    )
    download(
        "https://storage.googleapis.com/mediapipe-models/face_landmarker/face_landmarker/float16/1/face_landmarker.task",
        MODELS / "face_landmarker.task",
        "64184e229b263107bc2b804c6625db1341ff2bb731874b0bcc2fe6544e0bc9ff",
    )
    if not all(valid(MODELS / file, sha) for file, sha in weights.items()):
        with TemporaryDirectory(dir=MODELS) as tmp:
            archive = Path(tmp) / "buffalo.zip"
            download(
                "https://github.com/deepinsight/insightface/releases/download/v0.7/buffalo_s.zip",
                archive,
                "d85a87f503f691807cd8bb97128bdf7a0660326cd9cd02657127fa978bab8b5e",
            )
            with ZipFile(archive) as z:
                for file, sha in weights.items():
                    path = Path(z.extract(file, tmp))
                    if not valid(path, sha):
                        raise ValueError(file)
                    path.replace(MODELS / file)
    for pack, checksum, files in [
        (
            "m",
            "d98264bd8f2dc75cbc2ddce2a14e636e02bb857b3051c234b737bf3b614edca9",
            {"det_2.5g.onnx": "041f73f47371333d1d17a6fee6c8ab4e6aecabefe398ff32cca4e2d5eaee0af9"},
        ),
        (
            "l",
            "80ffe37d8a5940d59a7384c201a2a38d4741f2f3c51eef46ebb28218a7b0ca2f",
            {
                "det_10g.onnx": "5838f7fe053675b1c7a08b633df49e7af5495cee0493c7dcf6697200b85b5b91",
                "w600k_r50.onnx": "4c06341c33c2ca1f86781dab0e829f88ad5b64be9fba56e56bc9ebdefc619e43",
            },
        ),
    ]:
        if all(valid(MODELS / file, sha) for file, sha in files.items()):
            continue
        with TemporaryDirectory(dir=MODELS) as tmp:
            archive = Path(tmp) / "models.zip"
            download(
                f"https://github.com/deepinsight/insightface/releases/download/v0.7/buffalo_{pack}.zip",
                archive,
                checksum,
            )
            with ZipFile(archive) as z:
                for file, sha in files.items():
                    path = Path(z.extract(("buffalo_m/" if pack == "m" else "") + file, tmp))
                    if not valid(path, sha):
                        raise ValueError(file)
                    path.replace(MODELS / file)
    if "--tests" in sys.argv:
        photos = ROOT / "tests/images"
        download(
            "https://raw.githubusercontent.com/scikit-image/scikit-image/v0.24.0/skimage/data/astronaut.png",
            photos / "astronaut.png",
            "88431cd9653ccd539741b555fb0a46b61558b301d4110412b5bc28b5e3ea6cb5",
        )
        download(
            "https://raw.githubusercontent.com/matplotlib/matplotlib/v3.10.0/lib/matplotlib/mpl-data/sample_data/grace_hopper.jpg",
            photos / "grace.jpg",
            "a8ca6d734765703b09728ab47fe59f473d93ae3967fc24c7c0288c3c7adb7130",
        )
