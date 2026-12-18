import { api } from "../../services/http";
export const session = (signal) =>
  api("/session", "GET", undefined, { signal });
export const unlock = (password, setup) =>
  api("/session", "POST", { password, setup });
export const beginFace = (signal) =>
  api("/session/face", "POST", { consent: true }, { signal });
export const verifyFace = (blob, signal) =>
  api("/session/face/frames", "POST", blob, { signal });
export const cancelFace = () => api("/session/face", "DELETE");
export const logout = () => api("/session", "DELETE");
