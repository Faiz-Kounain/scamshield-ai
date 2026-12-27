import { defineConfig } from "@playwright/test";

export default defineConfig({
  testDir: "./e2e",
  workers: 1,
  retries: 0,
  timeout: 15000,
  preserveOutput: "never",
  reporter: "list",
  use: {
    baseURL: "http://127.0.0.1:8134",
    trace: "off",
    screenshot: "off",
    video: "off",
    serviceWorkers: "block",
  },
  projects: [
    { name: "desktop", use: { viewport: { width: 1366, height: 900 } } },
    { name: "mobile", use: { viewport: { width: 360, height: 800 }, isMobile: true, hasTouch: true } },
  ],
  webServer: {
    cwd: "..",
    command: process.platform === "win32"
      ? ".\\.venv\\Scripts\\python.exe -m uvicorn scamshield.api.main:app --host 127.0.0.1 --port 8134 --no-access-log"
      : ".venv/bin/python -m uvicorn scamshield.api.main:app --host 127.0.0.1 --port 8134 --no-access-log",
    url: "http://127.0.0.1:8134/",
    reuseExistingServer: false,
    timeout: 25000,
  },
});
