import { reason } from "../../src/components/Notice/reason";
import { MemoryRouter } from "react-router-dom";
import EngineStatus from "../../src/recognition/components/EngineStatus/EngineStatus";
import { afterEach, expect, it, vi } from "vitest";
import {
  cleanup,
  fireEvent,
  render,
  screen,
  waitFor,
} from "@testing-library/react";
import { applyTheme, currentTheme } from "../../src/store/theme";
import Dial from "../../src/registration/components/Dial/Dial";
import ScanForm from "../../src/registration/components/ScanForm/ScanForm";
import ScanPage from "../../src/registration/pages/ScanPage";
import Results from "../../src/recognition/components/Results/Results";
import Person from "../../src/people/components/Person/Person";
import Edit from "../../src/people/components/Edit/Edit";
import { api } from "../../src/services/http";
import { devices, release, openCamera } from "../../src/services/camera";

import Login from "../../src/access/components/Login/Login";
afterEach(() => {
  cleanup();
  vi.unstubAllGlobals();
  vi.restoreAllMocks();
});
it("guarda tema y permite cambiarlo", () => {
  applyTheme("dark");
  expect(currentTheme()).toBe("dark");
  applyTheme("light");
  expect(document.documentElement.dataset.theme).toBe("light");
});
it("el anillo solo avanza según el estado recibido", () => {
  const { rerender } = render(
    <Dial scan={{ covered: [2, 3], total: 16, angle: 10 }} />,
  );
  expect(screen.getByRole("progressbar").getAttribute("aria-valuenow")).toBe(
    "2",
  );
  rerender(
    <Dial
      scan={{
        covered: Array.from({ length: 16 }, (_, i) => i),
        total: 16,
        phase: "done",
        photo: "data:image/jpeg;base64,AAAA",
      }}
    />,
  );
  expect(screen.getByRole("progressbar").getAttribute("aria-valuenow")).toBe(
    "16",
  );
  expect(screen.getByAltText("Fotografía frontal")).toBeTruthy();
});
it("pide consentimiento antes del escaneo", () => {
  render(
    <MemoryRouter>
      <ScanPage />
    </MemoryRouter>,
  );
  expect(screen.getByRole("checkbox").required).toBe(true);
  expect(screen.queryByRole("textbox")).toBeNull();
});
it("no acepta un guardado fallido y permite repetir", async () => {
  const again = vi.fn();
  vi.stubGlobal(
    "fetch",
    vi.fn().mockResolvedValue(
      new Response(
        JSON.stringify({
          detail: "Escaneo incompleto",
          requestId: "prueba",
          status: 409,
        }),
        { status: 409 },
      ),
    ),
  );
  render(<ScanForm scan={{ id: "a" }} name="Ana" repeat={again} />);
  fireEvent.click(screen.getByText("Guardar rostro"));
  expect((await screen.findByRole("alert")).textContent).toContain(
    "Escaneo incompleto · Ref. prueba",
  );
  fireEvent.click(screen.getByText("Repetir"));
  expect(again).toHaveBeenCalledOnce();
});
it("muestra la puntuación y los desconocidos", async () => {
  vi.stubGlobal(
    "fetch",
    vi.fn().mockResolvedValue(
      new Response(
        JSON.stringify({
          ok: true,
          threshold: 0.48,
          provider: "CPUExecutionProvider",
          profile: "light",
        }),
      ),
    ),
  );
  render(
    <>
      <Results
        faces={[
          { track: 3, known: true, name: "Ada", score: 0.842 },
          { track: 4, known: false, name: "Desconocido", score: null },
        ]}
        mode="live"
      />
      <EngineStatus latency={82} />
    </>,
  );
  await screen.findByText("En línea");
  for (const text of ["0.842", "Ada", "Desconocido", "82 ms"])
    expect(screen.getByText(text)).toBeTruthy();
});
it("conecta las acciones de la ficha y confirma el borrado", async () => {
  const p = {
      name: "Ana",
      id: "42",
      samples: 17,
      quality: 0.9,
      coverage: 16,
      total: 16,
    },
    select = vi.fn(),
    changed = vi.fn();
  render(
    <MemoryRouter>
      <Person person={p} select={select} />
    </MemoryRouter>,
  );
  fireEvent.click(screen.getByLabelText("Editar Ana"));
  expect(select).toHaveBeenCalledWith({ person: p });
  fireEvent.click(screen.getByLabelText("Eliminar Ana"));
  expect(select).toHaveBeenCalledWith({ person: p, deleting: true });
  vi.stubGlobal(
    "fetch",
    vi.fn().mockResolvedValue(new Response(null, { status: 204 })),
  );
  render(<Edit person={p} deleting changed={changed} />);
  fireEvent.click(screen.getByText("Eliminar"));
  await waitFor(() => expect(changed).toHaveBeenCalledOnce());
  expect(fetch).toHaveBeenCalledWith(
    "/api/people/42",
    expect.objectContaining({ method: "DELETE" }),
  );
});
it("impide configurar contraseñas distintas", async () => {
  render(<Login setup />);
  fireEvent.change(screen.getByLabelText("Contraseña"), {
    target: { value: "A".repeat(12) },
  });
  fireEvent.change(screen.getByLabelText("Repetir contraseña"), {
    target: { value: "B".repeat(12) },
  });
  fireEvent.click(screen.getByText("Crear contraseña"));
  expect(screen.getByRole("alert").textContent).toContain("no coinciden");
});
it("explica fallos de red, permisos y limpieza", async () => {
  vi.stubGlobal("fetch", vi.fn().mockRejectedValue(new TypeError()));
  await expect(api("/x")).rejects.toThrow("conectar");
  const stop = vi.fn();
  release({ getTracks: () => [{ stop }] });
  expect(stop).toHaveBeenCalledOnce();
  vi.stubGlobal("navigator", {
    mediaDevices: {
      enumerateDevices: async () => [{ kind: "audioinput" }],
      getUserMedia: async () => {
        throw new DOMException("", "NotAllowedError");
      },
    },
  });
  expect(await devices()).toEqual([]);
  await expect(openCamera()).rejects.toHaveProperty("name", "NotAllowedError");
  await expect(openCamera().catch(reason)).resolves.toContain("denegado");
});
