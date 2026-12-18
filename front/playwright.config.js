import { defineConfig } from "@playwright/test";
import path from "node:path";
const baseURL = "http://127.0.0.1:8765";
import { randomUUID } from "node:crypto";
process.env.IRIS_TEST_SECRET ??= randomUUID();
const windows = process.platform === "win32";
export default defineConfig({
  testDir: "tests/e2e",
  workers: 1,
  timeout: 65000,
  expect: { timeout: 15000 },
  use: {
    baseURL,
    launchOptions: {
      channel: windows ? "chrome" : undefined,
      args: [
        "--use-fake-device-for-media-stream",
        "--use-fake-ui-for-media-stream",
        "--use-file-for-fake-video-capture=" +
          path.resolve("../back/tests/images/face.y4m"),
      ],
    },
  },
  projects: [
    { name: "escritorio", use: { viewport: { width: 1366, height: 900 } } },
    {
      name: "movil",
      use: {
        viewport: { width: 390, height: 844 },
        isMobile: true,
        hasTouch: true,
      },
    },
  ],
  webServer: [8765, 8766].map((port) => ({
    command:
      (windows ? ".venv\\Scripts\\python.exe" : ".venv/bin/python") +
      " e2e_server.py" + (port === 8766 ? " --expressions" : ""),
    cwd: "../back",
    env: { PYTHONPATH: "src" },
    url: "http://127.0.0.1:" + port + "/api/health",
    timeout: 120000,
    reuseExistingServer: false,
  })),
});
