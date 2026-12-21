import { act, cleanup, render, screen } from "@testing-library/react";
import { afterEach, expect, it, vi } from "vitest";
import EngineStatus from "../../src/recognition/components/EngineStatus/EngineStatus";
import { streamVideo } from "../../src/recognition/services/recognize";
import { frame } from "../../src/services/camera";

const cpu = {
  ok: true,
  provider: "CPUExecutionProvider",
  profile: "light",
  resolution: 384,
};
const video = { videoWidth: 1280, videoHeight: 720 };

afterEach(() => {
  cleanup();
  vi.useRealTimers();
  vi.unstubAllGlobals();
  vi.restoreAllMocks();
});

// jsdom carece de cámara y codificador JPEG. Playwright prueba ambos en Chrome.
function canvas() {
  const drawImage = vi.fn();
  vi.spyOn(HTMLCanvasElement.prototype, "getContext").mockReturnValue({
    drawImage,
  });
  vi.spyOn(HTMLCanvasElement.prototype, "toBlob").mockImplementation((done) =>
    done(new Blob(["frame"], { type: "image/jpeg" })),
  );
  return drawImage;
}

function transport() {
  const socket = { readyState: 1, send: vi.fn(), close: vi.fn() };
  vi.stubGlobal(
    "WebSocket",
    class {
      constructor() {
        return socket;
      }
    },
  );
  return socket;
}

it("ajusta el siguiente JPEG sin abrir otra conexión ni acumular envíos", async () => {
  vi.useFakeTimers();
  const draw = canvas();
  const socket = transport();
  const failed = vi.fn();
  let engine = null;
  const stop = streamVideo(video, vi.fn(), failed, () => engine);
  await socket.onopen();
  expect(draw).toHaveBeenLastCalledWith(video, 0, 0, 1280, 720, 0, 0, 960, 540);
  await vi.advanceTimersByTimeAsync(500);
  expect(socket.send).toHaveBeenCalledOnce();
  for (const [info, width] of [
    [cpu, 640],
    [{ ...cpu, profile: "balanced", resolution: 448 }, 672],
    [{ ...cpu, resolution: 512 }, 768],
    [{ ...cpu, resolution: 576 }, 864],
    [{ ...cpu, resolution: 640 }, 960],
    [{ ...cpu, profile: "top" }, 960],
    [{ ...cpu, provider: "CUDAExecutionProvider" }, 960],
    [{ ...cpu, resolution: null }, 960],
    [{ ...cpu, resolution: -1 }, 960],
  ]) {
    engine = info;
    socket.onmessage({ data: JSON.stringify({ faces: [] }) });
    await vi.advanceTimersByTimeAsync(50);
    expect(draw).toHaveBeenLastCalledWith(
      video,
      0,
      0,
      1280,
      720,
      0,
      0,
      width,
      (width * 9) / 16,
    );
  }
  stop();
  expect(socket.close).toHaveBeenCalledOnce();
  expect(vi.getTimerCount()).toBe(0);
  expect(failed).not.toHaveBeenCalled();
});

it("mantiene el recorte de registro y respeta las cámaras pequeñas", async () => {
  const draw = canvas();
  await frame(video, true);
  expect(draw).toHaveBeenLastCalledWith(
    video,
    280,
    0,
    720,
    720,
    0,
    0,
    640,
    640,
  );
  const small = { videoWidth: 360, videoHeight: 640 };
  await frame(small, false, 640);
  expect(draw).toHaveBeenLastCalledWith(small, 0, 0, 360, 640, 0, 0, 360, 640);
});

it("descarta errores de codificación al detener la cámara", async () => {
  canvas();
  const socket = transport();
  const failed = vi.fn();
  let finish;
  HTMLCanvasElement.prototype.toBlob.mockImplementation((done) => {
    finish = done;
  });
  const stop = streamVideo(video, vi.fn(), failed);
  const pending = socket.onopen();
  stop();
  finish(null);
  await pending;
  expect(socket.send).not.toHaveBeenCalled();
  expect(failed).not.toHaveBeenCalled();
});

it("prioriza el estado en directo si la consulta inicial llega tarde", async () => {
  const source = new EventTarget();
  source.close = vi.fn();
  vi.stubGlobal(
    "EventSource",
    class {
      constructor() {
        return source;
      }
    },
  );
  const request = Promise.withResolvers();
  vi.stubGlobal("fetch", () => request.promise);
  const update = vi.fn();
  const view = render(<EngineStatus authenticated onSystem={update} />);
  await act(async () => {
    source.dispatchEvent(
      new MessageEvent("health", { data: JSON.stringify(cpu) }),
    );
    request.resolve(Response.json({ ...cpu, profile: "top" }));
  });
  expect(screen.getByText("CPU · Ligero")).toBeTruthy();
  expect(update).toHaveBeenCalledExactlyOnceWith(cpu);
  act(() => source.onerror());
  expect(update).toHaveBeenLastCalledWith(null);
  view.unmount();
  expect(source.close).toHaveBeenCalledOnce();
});
