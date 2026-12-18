import { api } from "../../services/http";
export const health = (signal) => api("/health", "GET", undefined, { signal });
export const events = () => new EventSource("/api/events");
