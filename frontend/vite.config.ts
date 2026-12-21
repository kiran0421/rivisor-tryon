import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";

// Relative base: the same build works under any BASE_PATH (e.g. /try-on/) and behind a merchant proxy.
export default defineConfig({
  base: "./",
  plugins: [react()],
  server: {
    proxy: { "/try-on/api": "http://localhost:8000", "/try-on/media": "http://localhost:8000",
             "/try-on/ws": { target: "ws://localhost:8000", ws: true } },
  },
});
