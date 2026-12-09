// Kopiert die fertige Website in den Ordner dist/ (Ausgabeordner für Hoster).
// Keine Abhängigkeiten nötig. Die HTML-Seiten selbst werden mit _src/build.py erzeugt
// und liegen bereits fertig im Repository.
//
// Wartungsmodus: Liegt im Hauptordner eine Datei namens WARTUNG (oder ist beim Build
// die Umgebungsvariable WARTUNG=1 gesetzt), wird statt der Website auf allen Seiten
// die Wartungsseite (wartung.html) ausgeliefert.
import { cpSync, mkdirSync, readdirSync, rmSync, existsSync, writeFileSync, readFileSync } from "node:fs";

const OUT = "dist";
const maintenance = existsSync("WARTUNG") || process.env.WARTUNG === "1";
rmSync(OUT, { recursive: true, force: true });
mkdirSync(OUT);
const pages = readdirSync(".").filter((f) => /\.html$/.test(f));
for (const f of readdirSync(".")) if (/\.(html|xml|txt|php|ico|webmanifest)$/.test(f)) cpSync(f, `${OUT}/${f}`);
cpSync("assets", `${OUT}/assets`, { recursive: true });
if (existsSync(".htaccess")) cpSync(".htaccess", `${OUT}/.htaccess`);

if (maintenance) {
  const page = readFileSync("wartung.html");
  for (const f of pages) writeFileSync(`${OUT}/${f}`, page);
  writeFileSync(`${OUT}/robots.txt`, "User-agent: *\nDisallow: /\n");
  console.log("WARTUNGSMODUS: Alle Seiten zeigen die Wartungsseite.");
}
if (!existsSync(`${OUT}/index.html`)) throw new Error("index.html fehlt");
console.log("Website nach dist/ kopiert:", readdirSync(OUT).join(", "));
