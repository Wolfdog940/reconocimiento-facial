export class ApiError extends Error {
  constructor(data) {
    super(data.detail + (data.requestId ? " · Ref. " + data.requestId : ""));
    this.status = data.status;
    this.code = data.code;
  }
}
export async function api(path, method = "GET", input, options = {}) {
  const binary = input instanceof Blob;
  let response;
  try {
    response = await fetch("/api" + path, {
      method,
      headers: input && !binary ? { "Content-Type": "application/json" } : {},
      body: binary ? input : JSON.stringify(input),
      ...options,
    });
  } catch (e) {
    if (e.name === "AbortError") throw e;
    throw new DOMException("Error al conectar", "Network");
  }
  if (response.status === 204) return;
  const data = await response.json().catch(() => {
    throw new Error(
      "Respuesta inválida del servicio (HTTP " + response.status + ").",
    );
  });
  if (!response.ok) {
    if (response.status === 401) window.dispatchEvent(new Event("expired"));
    throw new ApiError(data);
  }
  return data;
}
