const messages = {
  NotAllowedError: "Permiso de cámara denegado. Habilítalo en el navegador.",
  NotFoundError: "No se encontró ninguna cámara conectada.",
  NotReadableError:
    "La cámara está ocupada o no responde. Cierra las demás aplicaciones que la usan.",
  OverconstrainedError: "La cámara seleccionada ya no está disponible.",
  NoCamera: "La cámara requiere HTTPS o localhost y un navegador compatible.",
  NoFrame: "La cámara no entrega fotogramas.",
  Encode: "No se pudo codificar el fotograma.",
  Network:
    "No se pudo conectar con el servicio local. Comprueba que esté iniciado.",
};
export function reason(e) {
  if (e.name === "Disconnected")
    return "Vídeo desconectado (" + e.message + "). Reconectando…";
  return messages[e.name] || e.message;
}
