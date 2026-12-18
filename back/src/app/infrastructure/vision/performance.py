import os
from time import perf_counter


def threads():
    return max(1, min(4, (os.process_cpu_count() or 2) // 2))


class AdaptiveResolution:
    sizes = (320, 384, 448, 512, 576, 640)

    def __init__(self):
        self.index = 1
        self.average = 0.0
        self.frames = 0

    @property
    def size(self):
        return self.sizes[self.index]

    def calibrate(self, detect):
        detect(384)
        start = perf_counter()
        for _ in range(3):
            detect(384)
        latency = max(0.001, (perf_counter() - start) / 3)
        self.index = max(
            (i for i, n in enumerate(self.sizes) if latency * (n / 384) ** 2 <= 0.048), default=0
        )

        return latency

    def update(self, elapsed: float):
        self.frames += 1
        self.average = 0.8 * self.average + 0.2 * elapsed if self.average else elapsed
        if self.frames % 8 == 0:
            if self.average > 0.145:
                self.index = max(0, self.index - 1)
            elif self.average < 0.075:
                self.index = min(len(self.sizes) - 1, self.index + 1)
