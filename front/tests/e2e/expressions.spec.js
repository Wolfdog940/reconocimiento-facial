import { expect, test } from "@playwright/test";

test.use({ baseURL: "http://127.0.0.1:8766" });

test("reconoce una expresión, conserva el historial y permite reiniciarlo", async ({
  page,
}, info) => {
  const session = await page.request.get("/api/session");
  const auth = await page.request.post("/api/session", {
    data: {
      password: process.env.IRIS_TEST_SECRET,
      setup: !(await session.json()).configured,
    },
  });
  expect(auth.ok()).toBeTruthy();
  await page.goto("/");
  await expect(
    page.getByRole("button", { name: "Cerrar sesión" }),
  ).toBeVisible();
  await page
    .getByLabel("Archivo de imagen")
    .setInputFiles("../back/tests/images/astronaut.png");
  await expect(page.getByText(/Alegría/)).toBeVisible();
  await page.getByRole("link", { name: "Personas" }).click();
  const stats = page.getByRole("region", { name: "Expresiones de Ana" });
  const reset = stats.getByRole("button", {
    name: "Reiniciar estadísticas de Ana",
  });
  await expect(stats).toContainText("1 detección");
  await page.reload();
  await expect(stats.getByText(/100\s*%/)).toBeVisible();
  await expect(stats.getByRole("term")).toHaveCount(7);
  expect(
    await page.evaluate(
      () => document.documentElement.scrollWidth <= innerWidth,
    ),
  ).toBeTruthy();
  await page.screenshot({
    path: info.outputPath("expresiones.png"),
    fullPage: true,
  });
  await reset.click();
  await page.getByRole("button", { name: "Cancelar" }).click();
  await expect(stats).toContainText("1 detección");
  await reset.click();
  await page
    .getByRole("dialog")
    .getByRole("button", { name: "Reiniciar", exact: true })
    .click();
  await expect(stats).toContainText("Sin detecciones");
  await expect(reset).toBeDisabled();
  await expect(stats.getByRole("definition")).toHaveText(Array(7).fill("—"));
  await page.reload();
  await expect(stats).toContainText("Sin detecciones");
  await page.getByRole("link", { name: "Reconocimiento" }).click();
  await page.getByRole("button", { name: "Iniciar cámara" }).click();
  const box = page.getByRole("group", { name: "Rostro 1 de Ana" });
  await expect(box.getByText(/Alegría/)).toBeVisible();
  await page.screenshot({
    path: info.outputPath("directo.png"),
    fullPage: true,
  });
  await page.getByRole("button", { name: "Detener" }).click();
  await expect(box).toHaveCount(0);
  await page.getByRole("link", { name: "Personas" }).click();
  await expect(reset).toBeEnabled();
  await reset.click();
  await page
    .getByRole("dialog")
    .getByRole("button", { name: "Reiniciar", exact: true })
    .click();
  await expect(stats).toContainText("Sin detecciones");
});
