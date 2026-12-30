import { defineConfig } from "@playwright/test";

const localURL = (port: number) => `http://127.0.0.1:${port}`;
const python = process.platform === "win32"
  ? ".\\.venv\\Scripts\\python.exe"
  : ".venv/bin/python";

export default defineConfig({
  testDir: "./e2e",
  workers: 1,
  retries: 0,
  timeout: 15000,
  preserveOutput: "never",
  reporter: "list",
  use: {
    trace: "off",
    screenshot: "off",
    video: "off",
    serviceWorkers: "block",
  },
  projects: [
    { name: "desktop", use: { baseURL: localURL(8134), viewport: { width: 1366, height: 900 } } },
    { name: "mobile", use: { baseURL: localURL(8135), viewport: { width: 360, height: 800 }, isMobile: true, hasTouch: true } },
  ],
  // Give each project a fresh production rate limiter. Both use the same
  // application and snapshot, without changing the per-client request limit.
  webServer: [8134, 8135].map(port => ({
    cwd: "..",
    command: `${python} -m uvicorn scamshield.api.main:app --host 127.0.0.1 --port ${port} --no-access-log`,
    url: localURL(port) + "/",
    reuseExistingServer: false,
    timeout: 25000,
  })),
});
