// Builds ../milkdown.js and ../LICENSES.txt from entry.js:  npm ci && npm run build
import { build } from "esbuild";
import { readFileSync, writeFileSync, readdirSync } from "node:fs";
import { dirname, join, resolve } from "node:path";
import { fileURLToPath } from "node:url";

const here = dirname(fileURLToPath(import.meta.url));
const out = resolve(here, "..");
const result = await build({
  entryPoints: [join(here, "entry.js")], bundle: true, minify: true, format: "iife", target: "es2020",
  outfile: join(out, "milkdown.js"), metafile: true, legalComments: "none", logLevel: "warning",
});

// One notice per package that ended up in the file, with its licence text.
const packages = new Map();
for (const input of Object.keys(result.metafile.inputs)) {
  const m = input.replace(/\\/g, "/").match(/^(.*node_modules\/((?:@[^/]+\/)?[^/]+))\//);
  if (m) packages.set(m[2], m[1]);
}
const notices = [];
for (const [name, dir] of [...packages].sort()) {
  const info = JSON.parse(readFileSync(join(here, dir, "package.json"), "utf8"));
  const file = readdirSync(join(here, dir)).find(f => /^licen[cs]e/i.test(f));
  const text = file ? readFileSync(join(here, dir, file), "utf8").trim() : "(no licence file in the package)";
  notices.push(`${name} ${info.version}\nLicence: ${info.license}\n\n${text}\n`);
}
writeFileSync(join(out, "LICENSES.txt"),
  "Third-party software bundled into milkdown.js (the on-page editor).\n" +
  "Rebuild with: cd vendor/src && npm ci && npm run build\n\n" +
  notices.join("\n" + "=".repeat(72) + "\n\n"));
console.log(`${packages.size} packages`);
