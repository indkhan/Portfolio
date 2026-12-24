// @ts-check
import { defineConfig } from "astro/config";

export default defineConfig({
  site: "https://portfolio-ten-sooty-60.vercel.app",
  output: "static",
  vite: { build: { chunkSizeWarningLimit: 900 } },
});
