import { fileURLToPath, URL } from "node:url";

import tailwindcss from "@tailwindcss/vite";
import react from "@vitejs/plugin-react";
import { defineConfig, loadEnv } from "vite";
import { VitePWA } from "vite-plugin-pwa";

export default defineConfig(({ mode }) => {
  // En desarrollo la API escucha en API_PORT de infra/.env (8000 si no está definido).
  const infraEnv = loadEnv(mode, fileURLToPath(new URL("../infra", import.meta.url)), "API_");
  const apiPort = infraEnv.API_PORT ?? "8000";

  return {
    plugins: [
      react(),
      tailwindcss(),
      VitePWA({
        registerType: "autoUpdate",
        manifest: {
          name: "OmniStay",
          short_name: "OmniStay",
          description: "Gestión hotelera para hoteles boutique e independientes",
          lang: "es-MX",
          display: "standalone",
          theme_color: "#0f172a",
          background_color: "#ffffff",
          icons: [],
        },
      }),
    ],
    resolve: {
      // Alias @/ que también usa shadcn/ui.
      alias: { "@": fileURLToPath(new URL("./src", import.meta.url)) },
    },
    server: {
      proxy: {
        "/api": {
          target: `http://localhost:${apiPort}`,
          rewrite: (path: string) => path.replace(/^\/api/, ""),
        },
        "/ws": { target: `ws://localhost:${apiPort}`, ws: true },
      },
    },
  };
});
