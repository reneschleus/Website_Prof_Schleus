// Kopiert die fertige Website in den Ordner dist/ (Ausgabeordner für Hoster).
// Keine Abhängigkeiten nötig. Die HTML-Seiten selbst werden mit _src/build.py erzeugt
// und liegen bereits fertig im Repository.
import { cpSync, mkdirSync, readdirSync, rmSync, existsSync } from "node:fs";

const OUT = "dist";
rmSync(OUT, { recursive: true, force: true });
mkdirSync(OUT);
const keep = (f) => /\.(html|xml|txt)$/.test(f) && f !== "README.md";
for (const f of readdirSync(".")) if (keep(f)) cpSync(f, `${OUT}/${f}`);
cpSync("assets", `${OUT}/assets`, { recursive: true });
if (!existsSync(`${OUT}/index.html`)) throw new Error("index.html fehlt");
console.log("Website nach dist/ kopiert:", readdirSync(OUT).join(", "));
