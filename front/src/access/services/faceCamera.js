import { openCamera, frame, release } from "../../services/camera";
import { beginFace, verifyFace, cancelFace } from "./session";

export function startVerification(video, device, report, done, fail) {
  const ctrl = new AbortController();
  const { signal } = ctrl;
  let stream,
    timer,
    pending = false;
  function close() {
    ctrl.abort();
    clearTimeout(timer);
    if (stream) {
      stream.getVideoTracks()[0].onended = null;
      release(stream);
      video.srcObject = null;
      stream = null;
    }
    if (pending) {
      pending = false;
      cancelFace().catch(() => {});
    }
  }
  function failure(error) {
    if (signal.aborted) return;
    close();
    fail(error);
  }
  async function next() {
    try {
      const blob = await frame(video, true);
      if (signal.aborted) return;
      const response = await verifyFace(blob, signal);
      if (signal.aborted) return;
      if (response.authenticated) {
        pending = false;
        close();
        done(response);
        return;
      }
      report(response);
      timer = setTimeout(next, 180);
    } catch (error) {
      failure(error);
    }
  }
  async function start() {
    if (signal.aborted) return;
    const camera = await openCamera(device);
    if (signal.aborted) {
      release(camera);
      return;
    }
    stream = camera;
    stream.getVideoTracks()[0].onended = () =>
      failure(new Error("Se ha desconectado la cámara."));
    video.srcObject = stream;
    await video.play();
    if (signal.aborted) return;
    const initial = await beginFace(signal);
    if (signal.aborted) return;
    pending = true;
    report(initial);
    await next();
  }
  Promise.resolve().then(start).catch(failure);
  return close;
}
