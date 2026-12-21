import { api, ApiError } from "../../services/http";
import { videoCounts } from "./counts";
import { frame } from "../../services/camera";
export const analyze = (file, signal) =>
  api("/recognize", "POST", file, { signal });

function captureWidth(engine) {
  if (
    engine?.provider !== "CPUExecutionProvider" ||
    !["light", "balanced"].includes(engine.profile) ||
    !Number.isInteger(engine.resolution) ||
    engine.resolution <= 0
  )
    return 960;
  // Mantén la proporción 960/640 del detector a máxima resolución.
  return Math.max(640, Math.min(960, Math.round(engine.resolution * 1.5)));
}

export function streamVideo(video, report, failed, getEngine) {
  const counts = videoCounts();
  let closed = false,
    socket,
    timer,
    watchdog,
    attempts = 0,
    start;
  function connect() {
    counts.reconnect();
    const ws = new WebSocket(
      (location.protocol === "https:" ? "wss://" : "ws://") +
        location.host +
        "/api/video",
    );
    socket = ws;
    async function send() {
      if (closed || ws.readyState !== 1) return;
      try {
        const blob = await frame(video, false, captureWidth(getEngine?.()));
        if (closed || ws.readyState !== 1) return;
        start = performance.now();
        ws.send(blob);
        watchdog = setTimeout(() => ws.close(), 32000);
      } catch (e) {
        if (closed || ws.readyState !== 1) return;
        failed(e);
        ws.close();
      }
    }
    ws.onopen = send;
    ws.onmessage = (e) => {
      if (closed) return;
      clearTimeout(watchdog);
      const data = JSON.parse(e.data);
      const latency = Math.round(performance.now() - start);
      if (data.code) failed(new ApiError(data));
      else {
        attempts = 0;
        report(data.faces, latency, counts.update(data.faces));
      }
      timer = setTimeout(send, data.code ? 800 : Math.max(0, 33 - latency));
    };
    ws.onclose = (e) => {
      clearTimeout(watchdog);
      clearTimeout(timer);
      if (closed) return;
      if (e.code === 1008) {
        window.dispatchEvent(new Event("expired"));
        return;
      }
      failed(new DOMException(String(e.code), "Disconnected"));
      timer = setTimeout(connect, Math.min(8000, 400 * 2 ** attempts++));
    };
  }
  connect();
  return () => {
    closed = true;
    clearTimeout(timer);
    clearTimeout(watchdog);
    socket?.close();
  };
}
