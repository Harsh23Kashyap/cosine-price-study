import { defineConfig, type Plugin } from "vite";
import { transform } from "esbuild";
import { readdirSync, readFileSync, statSync, writeFileSync } from "node:fs";
import { join } from "node:path";

// SITE_BASE is the path the host serves the site under; SITE_URL is the proposed public address,
// used only for the share card and the canonical link (the page stays noindex).
const SITE_URL = (process.env.SITE_URL ?? "https://cosine-price-study.pages.dev/").replace(/\/?$/, "/");

function siteUrl(): Plugin {
  return {
    name: "site-url",
    transformIndexHtml(html, ctx) {
      let out = html.replaceAll("%SITE_URL%", SITE_URL);
      return out;
    },
    generateBundle() {
      // no sitemap: the hosting rule for this study forbids one, and the page stays noindex
      this.emitFile({ type: "asset", fileName: "robots.txt", source: "User-agent: *\nAllow: /\n" });
    },
  };
}

// The taste kit is copied from public/kit unchanged; the built stylesheet and script copies in dist/kit are
// minified (comments and whitespace out) so a host without compression still serves small files.
function minifyKit(): Plugin {
  const walk = (dir: string): string[] => readdirSync(dir).flatMap((f) => { const p = join(dir, f); return statSync(p).isDirectory() ? walk(p) : [p]; });
  return {
    name: "minify-kit",
    apply: "build",
    async closeBundle() {
      for (const file of walk(join(process.cwd(), "dist", "kit"))) {
        // only these dist copies are minified; motion.js stays verbatim because the taste gate
        // recognises the kit's own headless-browser test only by the file's exact text
        const loader = file.endsWith(".css") ? "css" : file.endsWith(".js") && !file.endsWith(join("motion", "motion.js")) ? "js" : null;
        if (!loader) continue;
        const banner = "/*! tasteskill 2.5.1, MIT License, Copyright (c) 2026 Leonxlnx */";
        const out = await transform(readFileSync(file, "utf8"), { loader, minify: true, banner, format: loader === "js" ? "esm" : undefined });
        writeFileSync(file, out.code);
      }
    },
  };
}

export default defineConfig({
  base: process.env.SITE_BASE ?? "./",
  plugins: [siteUrl(), minifyKit()],
  build: { outDir: "dist", emptyOutDir: true, assetsInlineLimit: 0, rollupOptions: { input: { main: "index.html", notfound: "404.html" } } },
});
