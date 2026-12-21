export async function devices() {
  return ((await navigator.mediaDevices?.enumerateDevices()) || []).filter(
    (d) => d.kind === "videoinput",
  );
}
export function release(stream) {
  stream?.getTracks().forEach((t) => t.stop());
}
export async function openCamera(id) {
  if (!navigator.mediaDevices?.getUserMedia)
    throw new DOMException("MediaDevices", "NoCamera");
  return navigator.mediaDevices.getUserMedia({
    video: {
      ...(id ? { deviceId: { exact: id } } : { facingMode: "user" }),
      width: { ideal: 1280 },
      height: { ideal: 720 },
    },
    audio: false,
  });
}
export function frame(video, square = false, maxWidth = 960) {
  const c = document.createElement("canvas");
  const w = video.videoWidth,
    h = video.videoHeight;
  if (!w || !h) throw new DOMException("Video", "NoFrame");
  const side = Math.min(w, h);
  c.width = square ? Math.min(side, 640) : Math.min(maxWidth, w);
  c.height = square ? c.width : Math.round((h * c.width) / w);
  c.getContext("2d").drawImage(
    video,
    square ? (w - side) / 2 : 0,
    square ? (h - side) / 2 : 0,
    square ? side : w,
    square ? side : h,
    0,
    0,
    c.width,
    c.height,
  );
  return new Promise((ok, fail) =>
    c.toBlob(
      (blob) => (blob ? ok(blob) : fail(new DOMException("JPEG", "Encode"))),
      "image/jpeg",
      0.88,
    ),
  );
}
