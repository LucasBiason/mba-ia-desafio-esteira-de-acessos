import react from "@vitejs/plugin-react";
import { defineConfig } from "vitest/config";
import type { ProxyOptions } from "vite";

function proxy(prefix: string, target: string): ProxyOptions {
  const url = new URL(target);
  if (url.protocol !== "http:" || url.username || url.password || url.pathname !== "/" || url.search || url.hash) {
    throw new Error("Use uma origem HTTP local válida para cada serviço.");
  }
  return {
    target: url.origin,
    changeOrigin: true,
    rewrite: path => path.slice(prefix.length),
    configure(server) {
      server.on("proxyReq", request => {
        request.removeHeader("cookie");
        request.removeHeader("authorization");
      });
    },
  };
}

const local = {
  host: "127.0.0.1",
  strictPort: true,
  cors: false,
  proxy: {
    "^/api/pedidos(?:/[A-Za-z0-9_-]+(?:/respostas|/trilha)?)?$":
      proxy("/api", process.env.NIMBUS_API_URL ?? "http://127.0.0.1:8000"),
    "^/simuladores/admin/(estado|falhas|reset)(?:[?].*)?$":
      proxy("/simuladores", process.env.NIMBUS_SISTEMAS_URL ?? "http://127.0.0.1:8100"),
  },
};

export default defineConfig({
  plugins: [react()],
  server: local,
  preview: local,
  test: {
    environment: "jsdom",
    restoreMocks: true,
    coverage: {
      provider: "v8",
      include: ["src/**/*.{ts,tsx}"],
      reporter: ["text", "json", "html"],
      thresholds: { lines: 100, branches: 100, functions: 100, statements: 100, perFile: true },
    },
  },
});
