import { afterEach, expect, it, vi } from "vitest";
import {
  cleanup,
  fireEvent,
  render,
  screen,
  waitFor,
} from "@testing-library/react";
import { MemoryRouter } from "react-router-dom";
import PeoplePage from "../../src/people/pages/PeoplePage";
import ScanForm from "../../src/registration/components/ScanForm/ScanForm";
import CameraControls from "../../src/recognition/components/CameraControls/CameraControls";
import AppTheme from "../../src/theme/AppTheme";
import Header from "../../src/access/components/Header/Header";
import { useThemeStore } from "../../src/store/theme";

afterEach(() => {
  cleanup();
  vi.unstubAllGlobals();
});
it("el cambio de tema se refleja en Zustand, el documento y la cabecera", () => {
  render(
    <MemoryRouter>
      <AppTheme>
        <Header />
      </AppTheme>
    </MemoryRouter>,
  );
  const before = useThemeStore.getState().mode;
  fireEvent.click(screen.getByRole("button", { name: /Modo/ }));
  const after = useThemeStore.getState().mode;
  expect(after).not.toBe(before);
  expect(document.documentElement.dataset.theme).toBe(after);
  expect(localStorage.getItem("iris-theme")).toBe(after);
});
it("elige y detiene otra cámara", () => {
  const stop = vi.fn(),
    change = vi.fn();
  render(
    <CameraControls
      live
      list={[{ deviceId: "2", label: "Externa" }]}
      stop={stop}
      change={change}
    />,
  );
  fireEvent.change(screen.getByRole("combobox"), { target: { value: "2" } });
  expect(change).toHaveBeenCalledWith("2");
  fireEvent.click(screen.getByRole("button", { name: "Detener" }));
  expect(stop).toHaveBeenCalledOnce();
});
// Solo se sustituye el transporte HTTP. La página, los servicios y los componentes son reales.
it("compone el directorio, pagina y permite editar", async () => {
  const person = {
    id: "42",
    photo: "data:image/jpeg;base64,AA==",
    name: "Rosa",
    samples: 17,
    quality: 0.9,
    coverage: 16,
    total: 16,
  };
  const request = vi.fn(async (url, options) => {
    if (options.method === "PATCH") {
      Object.assign(person, JSON.parse(options.body));
      return Response.json(person);
    }
    return Response.json({ total: 13, items: [person] });
  });
  vi.stubGlobal("fetch", request);
  render(
    <MemoryRouter>
      <PeoplePage />
    </MemoryRouter>,
  );
  await screen.findByText("Rosa");
  fireEvent.click(screen.getByRole("button", { name: "Siguiente" }));
  await screen.findByText("Anterior");
  expect(request.mock.calls[1][0]).toContain("page=2");
  fireEvent.click(screen.getByLabelText("Editar Rosa"));
  fireEvent.change(screen.getByLabelText("Nombre"), {
    target: { value: "Rosa María" },
  });
  fireEvent.click(screen.getByRole("button", { name: "Guardar" }));
  await screen.findByText("Rosa María");
  fireEvent.click(screen.getByLabelText("Editar Rosa María"));
  fireEvent.change(screen.getByLabelText("Tipo de perfil"), {
    target: { value: "admin" },
  });
  const password = screen.getByLabelText("Contraseña de administración");
  fireEvent.change(password, { target: { value: "clave-de-prueba" } });
  fireEvent.click(screen.getByLabelText("Mostrar contraseña"));
  expect(password.type).toBe("text");
  fireEvent.click(screen.getByLabelText("Ocultar contraseña"));
  expect(password.type).toBe("password");
  fireEvent.click(screen.getByRole("button", { name: "Guardar" }));
  await screen.findByText("Administrador", {selector:"span"});
  expect(request).toHaveBeenCalledWith(
    "/api/people/42",
    expect.objectContaining({
      body: JSON.stringify({
        name: "Rosa María",
        admin: true,
        password: "clave-de-prueba",
      }),
    }),
  );
  fireEvent.click(screen.getByLabelText("Editar Rosa María"));
  fireEvent.change(screen.getByLabelText("Tipo de perfil"), {
    target: { value: "person" },
  });
  fireEvent.change(screen.getByLabelText("Contraseña de administración"), {
    target: { value: "clave-de-prueba" },
  });
  fireEvent.click(screen.getByRole("button", { name: "Guardar" }));
  await screen.findByText("Persona",{selector:"span"});
  expect(request).toHaveBeenCalledWith(
    "/api/people/42",
    expect.objectContaining({ method: "PATCH" }),
  );
}, 10000);
it("guarda únicamente nombre y referencia del escaneo", async () => {
  const saved = vi.fn();
  vi.stubGlobal(
    "fetch",
    vi.fn(async () => Response.json({ id: "42" })),
  );
  render(<ScanForm scan={{ id: "escaneo", photo: "foto" }} onSaved={saved} />);
  fireEvent.change(screen.getByLabelText("Nombre de la persona"), {
    target: { value: " Sol " },
  });
  fireEvent.click(screen.getByText("Guardar rostro"));
  await waitFor(() => expect(saved).toHaveBeenCalledOnce());
  expect(JSON.parse(fetch.mock.calls[0][1].body)).toEqual({
    name: "Sol",
    scan: "escaneo",
  });
});
