import { it, expect } from "vitest";
import { videoCounts, countFaces } from "../../src/recognition/services/counts";
it("cuenta cada pista una vez y actualiza la clasificación sin duplicarla", () => {
  const counts = videoCounts();
  const a = { track: 1, known: false };
  const b = { track: 2, known: true };
  const mixed = { total: 2, known: 1, unknown: 1 };
  expect(countFaces([a, b])).toEqual(mixed);
  expect(counts.update([a, b])).toEqual(mixed);
  expect(counts.update([b, a])).toEqual(mixed);
  const two = { total: 2, known: 2, unknown: 0 };
  expect(counts.update([{ ...a, known: true }, b])).toEqual(two);
  expect(counts.update([a])).toEqual(two);
  expect(counts.update([])).toEqual(two);
  counts.update([b]);
  counts.reconnect();
  expect(counts.update([b])).toEqual({ total: 4, known: 4, unknown: 0 });
});
