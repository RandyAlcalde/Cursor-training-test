import react from "@vitejs/plugin-react";
import { defineConfig } from "vitest/config";

export default defineConfig(({ mode }) => ({
  // `/app/` when `vite build --mode embed` (served by FastAPI); otherwise `/` for dev and tests.
  base: mode === "embed" ? "/app/" : "/",
  plugins: [react()],
  server: {
    // Bind IPv4 explicitly — on some Windows/Node setups "localhost" only listens on ::1,
    // so http://127.0.0.1:5173/ would fail with "connection refused".
    host: "127.0.0.1",
    port: 5173,
    proxy: {
      "/api": "http://127.0.0.1:8000",
    },
  },
  preview: {
    host: "127.0.0.1",
    port: 4173,
  },
  test: {
    environment: "jsdom",
    globals: true,
    setupFiles: "./src/test/setup.ts",
  },
}));
