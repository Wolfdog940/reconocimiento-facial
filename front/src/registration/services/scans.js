import { api } from "../../services/http";
export const begin = (target) =>
  api("/scans", "POST", { target, consent: true });
export const capture = (id, blob, signal) =>
  api("/scans/" + id + "/frames", "POST", blob, { signal });
export const finish = (id) => api("/scans/" + id + "/finish", "POST");
export const cancel = (id) =>
  api("/scans/" + id, "DELETE", undefined, { keepalive: true });
export const save = (scan, name) => api("/people", "POST", { scan, name });
