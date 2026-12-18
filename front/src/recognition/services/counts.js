export function countFaces(faces) {
  const known = faces.filter((f) => f.known).length;
  return { total: faces.length, known, unknown: faces.length - known };
}

// Los identificadores de pista se reutilizan al reconectar el WebSocket.
export function videoCounts() {
  let total = 0,
    known = 0,
    active = new Map();
  return {
    reconnect() {
      active.clear();
    },
    update(faces) {
      const current = new Map();
      for (const f of faces) {
        const seen = active.get(f.track);
        if (seen === undefined) total++;
        if (!seen && f.known) known++;
        current.set(f.track, Boolean(seen || f.known));
      }
      active = current;
      return { total, known, unknown: total - known };
    },
  };
}
