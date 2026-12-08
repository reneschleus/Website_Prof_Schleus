#!/usr/bin/env python3
"""Erzeugt die HTML-Seiten der Website aus _src/pages/*.html.

Jede Quelldatei beginnt mit einer Zeile  <!--meta {...} -->  (Titel, Beschreibung,
Menüpunkt). Kopf, Navigation und Fußzeile stehen nur hier und sind dadurch auf
allen Seiten identisch.

Aufruf (im Ordner der Website):  python3 _src/build.py
Die erzeugten Dateien liegen danach direkt im Hauptordner und werden so hochgeladen.
"""
import html, json, pathlib, re

ROOT = pathlib.Path(__file__).resolve().parent.parent
PAGES = ROOT / "_src" / "pages"

NAV = [
    ("ueber-mich", "ueber-mich.html", "Über mich"),
    ("themen-forschung", "themen-forschung.html", "Themen &amp; Forschung"),
    ("lehre", "lehre.html", "Lehre"),
    ("vortraege", "vortraege.html", "Vorträge"),
    ("research-sparring", "research-sparring.html", "Research-Sparring"),
]

LINKEDIN = "https://www.linkedin.com/in/prof-dr-ren%C3%A9-r-schleus-851a66130"
FHDW = "https://www.fhdw-hannover.de/fhdw-hannover-prof-dr-rene-r-schleus/"
SMF = "https://www.schleus-mafo.de/"

JSONLD = """  <script type="application/ld+json">
  {
    "@context": "https://schema.org",
    "@type": "Person",
    "name": "René R. Schleus",
    "honorificPrefix": "Prof. Dr.",
    "jobTitle": "Professor für Management, Business Analytics und Statistik",
    "worksFor": [
      { "@type": "CollegeOrUniversity", "name": "Fachhochschule für die Wirtschaft (FHDW) Hannover" },
      { "@type": "Organization", "name": "SMF Schleus Marktforschung GmbH" }
    ],
    "alumniOf": [
      { "@type": "CollegeOrUniversity", "name": "Freie Universität Berlin" },
      { "@type": "CollegeOrUniversity", "name": "Universität Augsburg" }
    ],
    "address": { "@type": "PostalAddress", "addressLocality": "Hannover", "addressCountry": "DE" },
    "sameAs": [
      "%s",
      "%s",
      "%s"
    ]
  }
  </script>
""" % (LINKEDIN, FHDW, SMF)

FAVICON = ("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 64 64'%3E"
           "%3Crect width='64' height='64' fill='%2321405a'/%3E%3Ctext x='50%25' y='56%25' "
           "text-anchor='middle' dominant-baseline='middle' font-family='Arial,sans-serif' "
           "font-size='30' font-weight='900' fill='%23ffffff'%3ERS%3C/text%3E%3C/svg%3E")


def head(meta):
    t = html.escape(meta["title"])
    d = html.escape(meta["description"])
    out = f"""<!DOCTYPE html>
<html lang="de">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{t}</title>
  <meta name="description" content="{d}">
"""
    if meta.get("noindex"):
        out += '  <meta name="robots" content="noindex, follow">\n'
    out += f"""  <meta name="author" content="Prof. Dr. René R. Schleus">
  <meta property="og:type" content="profile">
  <meta property="og:title" content="{t}">
  <meta property="og:description" content="{d}">
  <meta property="og:image" content="assets/img/og.jpg">
  <meta property="og:locale" content="de_DE">
  <meta name="theme-color" content="#21405a">
  <link rel="preload" href="assets/fonts/roboto-latin-900-normal.woff2" as="font" type="font/woff2" crossorigin>
  <link rel="preload" href="assets/fonts/roboto-latin-300-normal.woff2" as="font" type="font/woff2" crossorigin>
  <link rel="stylesheet" href="assets/style.css">
  <link rel="icon" href="{FAVICON}">
"""
    if meta.get("jsonld"):
        out += JSONLD
    return out + "</head>\n"


def header(active):
    items = []
    for key, href, label in NAV:
        cur = ' aria-current="page"' if key == active else ""
        items.append(f'        <li><a href="{href}"{cur}>{label}</a></li>')
    cur = ' aria-current="page"' if active == "kontakt" else ""
    items.append(f'        <li><a class="nav__cta" href="kontakt.html"{cur}>Kontakt</a></li>')
    return f"""<body>
<a class="skip" href="#main">Zum Inhalt springen</a>

<header class="site-head">
  <div class="wrap">
    <a class="brand" href="index.html" aria-label="Zur Startseite">
      <span class="brand__name">Prof. Dr. René R. Schleus</span>
      <span class="brand__role">Forschung · Lehre · Keynotes</span>
    </a>
    <button class="nav-toggle" aria-expanded="false" aria-controls="nav">Menü</button>
    <nav class="nav" id="nav" aria-label="Hauptnavigation">
      <ul>
{chr(10).join(items)}
      </ul>
    </nav>
  </div>
</header>

<main id="main">

"""


FOOTER = f"""
</main>

<footer class="site-foot">
  <div class="wrap">
    <div class="site-foot__top">
      <div>
        <a class="name" href="index.html">Prof. Dr. René R. Schleus</a>
        <p class="site-foot__claim">Research &amp; Marketing für die Rechts-, Steuer- und Finanzbranche</p>
      </div>
      <ul class="site-foot__nav">
        <li><a href="ueber-mich.html">Über mich</a></li>
        <li><a href="themen-forschung.html">Themen &amp; Forschung</a></li>
        <li><a href="lehre.html">Lehre</a></li>
        <li><a href="vortraege.html">Vorträge</a></li>
        <li><a href="research-sparring.html">Research-Sparring</a></li>
        <li><a href="kontakt.html">Kontakt</a></li>
      </ul>
    </div>
    <div class="site-foot__bottom">
      <ul>
        <li><a href="{LINKEDIN}" target="_blank" rel="noopener">LinkedIn</a></li>
        <li><a href="{SMF}" target="_blank" rel="noopener">SMF</a></li>
        <li><a href="{FHDW}" target="_blank" rel="noopener">FHDW</a></li>
        <li><a href="impressum.html">Impressum</a></li>
        <li><a href="datenschutz.html">Datenschutz</a></li>
      </ul>
      <span>© <span id="year">2026</span></span>
    </div>
  </div>
</footer>

<script src="assets/site.js" defer></script>
</body>
</html>
"""


def build():
    for src in sorted(PAGES.glob("*.html")):
        text = src.read_text(encoding="utf-8")
        m = re.match(r"<!--meta (.*?) -->\n", text)
        if not m:
            raise SystemExit(f"Keine meta-Zeile in {src.name}")
        meta = json.loads(m.group(1))
        body = text[m.end():]
        out = head(meta) + header(meta.get("nav", "")) + body + FOOTER
        (ROOT / meta["file"]).write_text(out, encoding="utf-8")
        print("erzeugt:", meta["file"])


if __name__ == "__main__":
    build()
