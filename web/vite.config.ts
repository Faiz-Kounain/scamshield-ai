import { defineConfig } from "vite";

export default defineConfig({
  server: {
    proxy: {
      "/analytics.json": { target: "http://127.0.0.1:8000" },
      "/api/analyze": { target: "http://127.0.0.1:8000" },
    },
  },
});
