import { test, expect } from "@playwright/test";
const password = process.env.IRIS_TEST_SECRET;
test("Cámara, imagen estática, acceso y alta incompleta", async ({
  page,
}, info) => {
  const errors = [];
  page.on("pageerror", (e) => errors.push(e.message));
  await page.goto("/#inexistente");
  const button = (name) => page.getByRole("button", { name, exact: true });
  await expect(
    page.getByRole("heading", { name: "Reconocimiento facial" }),
  ).toBeVisible();
  await expect(page.getByText("En línea")).toBeVisible();
  await expect(page.getByText("Cámara inactiva")).toBeVisible();
  await page.screenshot({
    path: info.outputPath("inicio.png"),
    fullPage: true,
  });
  expect(
    await page.evaluate(
      () => document.documentElement.scrollWidth <= innerWidth,
    ),
  ).toBeTruthy();
  await button("Modo oscuro").click();
  await page.reload();
  await expect(button("Modo claro")).toBeVisible();
  await button("Modo claro").click();
  await page
    .getByLabel("Archivo de imagen")
    .setInputFiles("../back/tests/images/grace.jpg");
  const modal = page.getByRole("dialog");
  await expect(modal).toBeVisible();
  await modal.getByLabel("Contraseña", { exact: true }).fill(password);
  const secret = modal.getByLabel("Contraseña", { exact: true });
  await expect(secret).toHaveAttribute("type", "password");
  await button("Mostrar contraseña").click();
  await expect(secret).toHaveAttribute("type", "text");
  await expect(secret).toHaveValue(password);
  await button("Ocultar contraseña").click();
  await expect(secret).toHaveAttribute("type", "password");
  if (await modal.getByText("Configura el acceso local").isVisible()) {
    await modal.getByLabel("Repetir contraseña").fill(password);
    await button("Crear contraseña").click();
  } else await button("Entrar").click();
  await expect(page.getByText("Rostro 1")).toBeVisible();
  await expect(
    page.getByText("Desconocido", { exact: true }).first(),
  ).toBeVisible();
  await expect(page.getByLabel("Desconocidos", { exact: true })).toHaveText(
    "1",
  );
  await button("Cerrar imagen").click();
  await page.getByLabel("Archivo de imagen").setInputFiles({
    name: "error.jpg",
    mimeType: "image/jpeg",
    buffer: Buffer.from("incorrecto"),
  });
  await expect(page.getByRole("alert")).toContainText("Imagen dañada");
  await button("Iniciar cámara").click();
  await expect(page.getByText("En directo")).toBeVisible();
  await expect(page.getByText("Rostro 1")).toBeVisible();
  await expect(page.getByLabel("Desconocidos", { exact: true })).toHaveText(
    "1",
  );
  await button("Detener").click();
  await expect(
    page.getByRole("heading", { name: /Detecciones\s*1/ }),
  ).toBeVisible();
  await expect(page.getByText("Resumen de la sesión")).toBeVisible();
  await expect(page.getByLabel("Desconocidos", { exact: true })).toHaveText(
    "1",
  );
  await expect(page.getByLabel("Reconocidos", { exact: true })).toHaveText("0");
  await button("Borrar resumen").click();
  await expect(
    page.getByRole("heading", { name: /Detecciones\s*0/ }),
  ).toBeVisible();
  await page.getByRole("link", { name: "Registrar", exact: true }).click();
  await page.getByRole("checkbox").check();
  await button("Comenzar escaneo").click();
  await expect(
    page.getByText("Mueve lentamente la cabeza formando un círculo"),
  ).toBeVisible();
  await expect(
    page.getByText("Gira un poco más hacia una marca gris"),
  ).toBeVisible();
  await expect(page.getByRole("progressbar")).toHaveAttribute(
    "aria-valuenow",
    "0",
  );
  await expect(page.getByText("Guardar rostro")).toHaveCount(0);
  await page.screenshot({ path: info.outputPath("scan.png"), fullPage: true });
  const canceled = page.waitForResponse(
    (r) => r.request().method() === "DELETE" && r.url().includes("/api/scans/"),
  );
  await button("Cancelar").click();
  expect((await canceled).status()).toBe(204);
  await page.getByRole("link", { name: "Personas" }).click();
  await expect(page.getByText("Aún no hay personas")).toBeVisible();
  await page.getByLabel("Buscar por nombre").fill("vacío");
  await expect(page.getByText("Sin coincidencias")).toBeVisible();
  await button("Cerrar sesión").click();
  await expect(button("Acceso de administración")).toBeVisible();
  expect(errors).toEqual([]);
});
