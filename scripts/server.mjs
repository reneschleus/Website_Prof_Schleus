// Minimaler Webserver ohne Abhängigkeiten – nur für Hoster, die eine Node.js-App erwarten.
// Liefert den Ordner dist/ aus (vorher "npm run build").
//
// Wartungsmodus: Umgebungsvariable WARTUNG=1 setzen und App neu starten. Dann erhalten
// alle Seitenaufrufe die Wartungsseite mit Status 503 („vorübergehend nicht verfügbar“),
// damit Suchmaschinen die Seite nicht abwerten. Bilder, Schriften und CSS bleiben erreichbar.
import { createServer } from "node:http";
import { readFile, stat } from "node:fs/promises";
import { extname, join, normalize } from "node:path";

const ROOT = new URL("../dist/", import.meta.url).pathname;
const PORT = process.env.PORT || 3000;
const TYPES = { ".html": "text/html; charset=utf-8", ".css": "text/css; charset=utf-8", ".js": "text/javascript; charset=utf-8",
  ".jpg": "image/jpeg", ".png": "image/png", ".svg": "image/svg+xml", ".woff2": "font/woff2", ".pdf": "application/pdf",
  ".xml": "application/xml", ".txt": "text/plain; charset=utf-8" };

const MAINTENANCE = process.env.WARTUNG === "1";

createServer(async (req, res) => {
  try {
    if (MAINTENANCE && !new URL(req.url, "http://x").pathname.startsWith("/assets/")) {
      const page = await readFile(join(ROOT, "wartung.html"));
      res.writeHead(503, { "Content-Type": "text/html; charset=utf-8", "Retry-After": "3600", "Cache-Control": "no-store" });
      return res.end(page);
    }
    let path = normalize(decodeURIComponent(new URL(req.url, "http://x").pathname)).replace(/^(\.\.[/\\])+/, "");
    let file = join(ROOT, path);
    if ((await stat(file).catch(() => null))?.isDirectory()) file = join(file, "index.html");
    const data = await readFile(file);
    res.writeHead(200, { "Content-Type": TYPES[extname(file)] || "application/octet-stream" });
    res.end(data);
  } catch {
    res.writeHead(404, { "Content-Type": "text/html; charset=utf-8" });
    res.end('<!DOCTYPE html><meta charset="utf-8"><title>Seite nicht gefunden</title><p>Seite nicht gefunden. <a href="/">Zur Startseite</a></p>');
  }
}).listen(PORT, () => console.log(`Website läuft auf Port ${PORT}${MAINTENANCE ? " (WARTUNGSMODUS)" : ""}`));
