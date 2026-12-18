import { afterEach, expect, it, vi } from "vitest";
import {
  cleanup,
  fireEvent,
  render,
  screen,
  within,
} from "@testing-library/react";
import { MemoryRouter } from "react-router-dom";
import PeoplePage from "../../src/people/pages/PeoplePage";
import Overlay from "../../src/recognition/components/Overlay/Overlay";
import ExpressionStats from "../../src/people/components/ExpressionStats/ExpressionStats";

afterEach(() => {
  cleanup();
  vi.unstubAllGlobals();
});

it("actualiza cada expresión en su recuadro aunque cambie el orden de las caras", () => {
  const ana = {
    track: 1,
    name: "Ana",
    known: true,
    box: [0.1, 0.3, 0.2, 0.4],
    score: 0.88,
    expression: "happy",
  };
  const eva = {
    ...ana,
    track: 2,
    name: "Eva",
    box: [0.7, 0.3, 0.2, 0.4],
    expression: "neutral",
  };
  const unknown = {
    ...ana,
    track: 3,
    known: false,
    name: "Desconocido",
    expression: "angry",
  };
  const { rerender } = render(
    <Overlay live ratio={1} faces={[ana, eva, unknown]} />,
  );
  const first = screen.getByRole("group", { name: "Rostro 1 de Ana" });
  const second = screen.getByRole("group", { name: "Rostro 2 de Eva" });
  expect(first.textContent).toContain("😊 Alegría");
  expect(first.textContent).toContain("Ana · 0.88");
  expect(second.textContent).toContain("😐 Neutral");
  expect(screen.queryByText(/Enfado/)).toBeNull();
  rerender(
    <Overlay
      live
      ratio={1}
      faces={[eva, { ...ana, expression: "surprised" }]}
    />,
  );
  expect(first.textContent).toContain("😮 Sorpresa");
  expect(second.textContent).toContain("😐 Neutral");
  expect(screen.queryByText(/Alegría/)).toBeNull();
  rerender(<Overlay live ratio={1} faces={[{ ...ana, expression: null }]} />);
  expect(first.textContent).toBe("Ana · 0.88");
  expect(screen.queryByText(/Neutral/)).toBeNull();
});

it("calcula los porcentajes con el total de la ficha y muestra las siete categorías", () => {
  render(
    <ExpressionStats
      person={{ name: "Eva", expressions: { happy: 2, neutral: 1 } }}
    />,
  );
  expect(screen.getByText("3 detecciones")).toBeTruthy();
  const terms = screen.getAllByRole("term");
  expect(terms).toHaveLength(7);
  expect(terms[0].textContent).toContain("Alegría");
  expect(terms[0].nextElementSibling.textContent).toMatch(/66,7\s*%/);
  expect(terms[1].nextElementSibling.textContent).toMatch(/33,3\s*%/);
  expect(screen.getAllByText(/^0\s*%$/)).toHaveLength(5);
});

it("mantiene los datos ante un fallo y reinicia solo la ficha seleccionada al reintentar", async () => {
  const items = ["Ana", "Eva"].map((name, id) => ({
    id: String(id),
    name,
    quality: 1,
    expressions: { sad: 2 },
  }));
  let attempts = 0;
  vi.stubGlobal(
    "fetch",
    vi.fn(async (url, options) => {
      if (options.method === "DELETE") {
        expect(url).toBe("/api/people/1/expressions");
        if (++attempts === 1)
          return Response.json(
            {
              detail: "SQLite ocupado",
              status: 503,
              code: "BASE_DATOS_NO_DISPONIBLE",
            },
            { status: 503 },
          );
        items[1].expressions = {};
        return new Response(null, { status: 204 });
      }
      return Response.json({ total: 2, items });
    }),
  );
  render(
    <MemoryRouter>
      <PeoplePage />
    </MemoryRouter>,
  );
  fireEvent.click(
    await screen.findByLabelText("Reiniciar estadísticas de Eva"),
  );
  const dialog = within(screen.getByRole("dialog"));
  expect(dialog.getByText("Eva")).toBeTruthy();
  fireEvent.click(dialog.getByText("Reiniciar"));
  expect((await dialog.findByRole("alert")).textContent).toContain(
    "SQLite ocupado",
  );
  expect(screen.getAllByText("2 detecciones")).toHaveLength(2);
  fireEvent.click(dialog.getByText("Reiniciar"));
  await screen.findByText("Sin detecciones");
  expect(screen.getByLabelText("Reiniciar estadísticas de Eva").disabled).toBe(
    true,
  );
  expect(screen.getByLabelText("Expresiones de Ana").textContent).toContain(
    "2 detecciones",
  );
});
