import { api } from "../../services/http";
export const list = (q, page, signal) =>
  api("/people?" + new URLSearchParams({ q, page }), "GET", undefined, {
    signal,
  });
export const getPerson = (id) => api("/people/" + id);
export const edit = (id, name, admin, password) =>
  api("/people/" + id, "PATCH", { name, admin, password });
export const remove = (id) => api("/people/" + id, "DELETE");
export const resetExpressions = (id) =>
  api("/people/" + id + "/expressions", "DELETE");
