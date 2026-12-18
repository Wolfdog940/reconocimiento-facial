import { api, ApiError } from "../../services/http";
import { videoCounts } from "./counts";
import { frame } from "../../services/camera";
export const analyze = (file, signal) =>
  api("/recognize", "POST", file, { signal });
export function streamVideo(video, report, failed) {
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
        const blob = await frame(video);
        if (closed || ws.readyState !== 1) return;
        start = performance.now();
        ws.send(blob);
        watchdog = setTimeout(() => ws.close(), 32000);
      } catch (e) {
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
