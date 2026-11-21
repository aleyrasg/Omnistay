import react from "@vitejs/plugin-react";
import { defineConfig } from "vite";
import { VitePWA } from "vite-plugin-pwa";

export default defineConfig({
  plugins: [
    react(),
    VitePWA({
      registerType: "autoUpdate",
      manifest: {
        name: "OmniStay",
        short_name: "OmniStay",
        description: "Gestión hotelera para PyMEs",
        lang: "es-MX",
        display: "standalone",
        theme_color: "#0f172a",
        background_color: "#ffffff",
        icons: [],
      },
    }),
  ],
  server: {
    proxy: {
      "/api": { target: "http://localhost:8000", rewrite: (p) => p.replace(/^\/api/, "") },
      "/ws": { target: "ws://localhost:8000", ws: true },
    },
  },
});
