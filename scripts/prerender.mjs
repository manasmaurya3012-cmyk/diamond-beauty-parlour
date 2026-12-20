// Renders the Hindi page to static HTML inside dist/index.html, so the first
// paint needs no JavaScript. React then hydrates it in the browser.
import fs from "node:fs/promises";
import path from "node:path";
import { fileURLToPath, pathToFileURL } from "node:url";

const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..");
const ssrDir = path.join(root, "dist-ssr");
const entry = (await fs.readdir(ssrDir)).find((f) => /^entry-server\.m?js$/.test(f));
if (!entry) throw new Error("SSR bundle not found in dist-ssr/");

const { render } = await import(pathToFileURL(path.join(ssrDir, entry)).href);
const file = path.join(root, "dist", "index.html");
const html = await fs.readFile(file, "utf8");
if (!html.includes("<!--app-html-->")) throw new Error("<!--app-html--> marker missing from dist/index.html");

await fs.writeFile(file, html.replace("<!--app-html-->", render()));
await fs.rm(ssrDir, { recursive: true, force: true });
console.log("Prerendered dist/index.html");
