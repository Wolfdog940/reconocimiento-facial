import { expect, test } from "@playwright/test";

test("adapta el JPEG al motor y conserva la vista previa a 720p", async ({
  page,
}) => {
  const session = await page.request.get("/api/session");
  const login = await page.request.post("/api/session", {
    data: {
      password: process.env.IRIS_TEST_SECRET,
      setup: !(await session.json()).configured,
    },
  });
  expect(login.ok()).toBeTruthy();
  const info = await (await page.request.get("/api/health")).json();
  expect(info.provider).toBe("CPUExecutionProvider");
  expect(info.profile).toBe("light");
  const limits = { 320: 640, 384: 640, 448: 672, 512: 768, 576: 864, 640: 960 };
  const width = limits[info.resolution];

  // La cámara virtual habitual mide 480 × 480 y nunca requiere reducción.
  await page.addInitScript(() => {
    // Observa el primer JPEG sin sustituir el envío al servidor de prueba.
    const send = WebSocket.prototype.send;
    window.firstFrame = new Promise((resolve) => {
      WebSocket.prototype.send = function (data) {
        send.call(this, data);
        WebSocket.prototype.send = send;
        resolve(data);
      };
    });
    navigator.mediaDevices.getUserMedia = async () => {
      const source = document.createElement("canvas");
      source.width = 1280;
      source.height = 720;
      const stream = source.captureStream(30);
      source.getContext("2d").fillRect(0, 0, 1280, 720);
      return stream;
    };
  });
  await page.goto("/");
  await expect(
    page.getByRole("button", { name: "Cerrar sesión" }),
  ).toBeVisible();
  await expect(page.getByText("CPU · Ligero")).toBeVisible();
  await page.getByRole("button", { name: "Iniciar cámara" }).click();
  await expect(page.getByText("Latencia")).toBeVisible();
  const sizes = await page.evaluate(async () => {
    const video = document.querySelector("video");
    const jpeg = await window.firstFrame;
    const image = await createImageBitmap(jpeg);
    const dimensions = [
      video.videoWidth,
      video.videoHeight,
      image.width,
      image.height,
    ];
    image.close();
    return [jpeg.type, ...dimensions];
  });
  expect(sizes).toEqual(["image/jpeg", 1280, 720, width, (width * 9) / 16]);
  await page.getByRole("button", { name: "Detener" }).click();
});
