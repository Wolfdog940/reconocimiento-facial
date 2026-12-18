import asyncio
from concurrent.futures import ProcessPoolExecutor
from concurrent.futures.process import BrokenProcessPool
from multiprocessing import get_context
from typing import TYPE_CHECKING

from app.domain.errors import Busy, Unavailable
from app.domain.faces import Face

if TYPE_CHECKING:
    from app.infrastructure.vision.engine import Engine
engine: "Engine"


def load(path, gpu):
    global engine
    from app.infrastructure.vision.engine import Engine

    engine = Engine(path, gpu)
    return engine.info()


def analyze(raw, mode):
    return engine.analyze(raw, mode), engine.info()


class Worker:
    def __init__(self, path, gpu):
        self.path, self.gpu = path, gpu
        self.slots = asyncio.Semaphore(3)
        self.pool = ProcessPoolExecutor(1, mp_context=get_context("spawn"))
        self.provider: dict = {}

    def status(self):
        if not self.provider:
            raise Unavailable()
        return self.provider

    async def start(self):
        for file in (
            "face_landmarker.task",
            "expressions.onnx",
            "det_500m.onnx",
            "det_2.5g.onnx",
            "det_10g.onnx",
            "w600k_mbf.onnx",
            "w600k_r50.onnx",
        ):
            if not (self.path / file).is_file():
                raise Unavailable(f"Falta {file}. Ejecuta python assets.py.")
        self.provider = await asyncio.get_running_loop().run_in_executor(
            self.pool, load, self.path, self.gpu
        )

    async def analyze(self, raw: bytes, mode: str) -> list[Face]:
        if not self.provider:
            raise Unavailable()
        if self.slots.locked():
            raise Busy()
        await self.slots.acquire()
        try:
            future = asyncio.get_running_loop().run_in_executor(self.pool, analyze, raw, mode)
            future.add_done_callback(lambda _: self.slots.release())
            faces, self.provider = await asyncio.wait_for(asyncio.shield(future), 30)
            return faces
        except BrokenProcessPool as exc:
            self.provider = {}
            raise Unavailable() from exc
        except TimeoutError as exc:
            raise Unavailable(
                "La inferencia ha superado 30 segundos. Prueba con menor resolución."
            ) from exc

    async def close(self):
        await asyncio.to_thread(self.pool.shutdown, cancel_futures=True)
