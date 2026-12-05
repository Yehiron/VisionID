/// <reference types="vitest/config" />
import react from "@vitejs/plugin-react";
import { defineConfig } from "vite";

// En desarrollo la web y la API comparten origen gracias al proxy (ADR-0002):
// las cookies de sesión nunca viajan entre orígenes distintos.
const apiTarget =
  process.env.SARA_API_PROXY ?? `http://localhost:${process.env.SARA_API_PORT ?? "8001"}`;

export default defineConfig({
  plugins: [react()],
  server: {
    port: 5173,
    strictPort: true,
    proxy: {
      "/api": { target: apiTarget, changeOrigin: false },
      "/health": { target: apiTarget, changeOrigin: false },
    },
  },
  test: {
    environment: "jsdom",
    globals: true,
    setupFiles: ["./src/test/setup.ts"],
    css: false,
  },
});
