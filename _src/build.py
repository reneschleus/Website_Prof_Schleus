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

# Basisadresse der Website (für Sitemap und kanonische Links) – nach Wahl der Domain anpassen
SITE_URL = "https://www.schleus.com"

NAV = [
    ("ueber-mich", "ueber-mich.html", "Über mich"),
    ("themen-forschung", "themen-forschung.html", "Forschung"),
    ("publikationen", "publikationen.html", "Publikationen"),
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
    "url": "%s/",
    "email": "mailto:r.schleus@schleus.com",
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
""" % (SITE_URL, LINKEDIN, FHDW, SMF)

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
  <link rel="canonical" href="{SITE_URL}/{'' if meta['file'] == 'index.html' else meta['file']}">
"""
    if meta.get("noindex"):
        out += '  <meta name="robots" content="noindex, follow">\n'
    out += f"""  <meta name="author" content="Prof. Dr. René R. Schleus">
  <meta property="og:type" content="profile">
  <meta property="og:title" content="{t}">
  <meta property="og:description" content="{d}">
  <meta property="og:image" content="{SITE_URL}/assets/img/og.jpg">
  <meta property="og:url" content="{SITE_URL}/{'' if meta['file'] == 'index.html' else meta['file']}">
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
    <a class="brand" href="index.html">
      <span class="brand__name">Prof. Dr. René R. Schleus</span>
      <span class="brand__role">Professor | Consultant | Speaker</span>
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
        <li><a href="themen-forschung.html">Forschung</a></li>
        <li><a href="publikationen.html">Publikationen</a></li>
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


# ---------------------------------------------------------------- Publikationen
TYPES = {
    "article": ("artikel", "Fachartikel"),
    "inproceedings": ("konferenz", "Konferenzbeitrag"),
    "conference": ("konferenz", "Konferenzbeitrag"),
    "incollection": ("buch", "Buchbeitrag"),
    "inbook": ("buch", "Buchbeitrag"),
    "book": ("studie", "Studie"),
    "phdthesis": ("dissertation", "Dissertation"),
    "techreport": ("studie", "Studie"),
    "misc": ("sonstiges", "Fachpublikation"),
}
FILTERS = [("alle", "Alle"), ("artikel", "Fachartikel"), ("konferenz", "Konferenzbeiträge"),
           ("buch", "Bücher &amp; Buchbeiträge"), ("dissertation", "Dissertation"), ("studie", "Studien")]


def parse_bib(text):
    entries, i = [], 0
    while True:
        m = re.compile(r"@(\w+)\s*\{\s*([^,\s]+)\s*,").search(text, i)
        if not m:
            return entries
        etype, key, j = m.group(1).lower(), m.group(2), m.end()
        fields, depth, k = {}, 1, j
        while depth and k < len(text):          # Ende des Eintrags finden
            depth += {"{": 1, "}": -1}.get(text[k], 0)
            k += 1
        body = text[j:k - 1]
        for fm in re.finditer(r"(\w+)\s*=\s*", body):
            pos = fm.end()
            if pos < len(body) and body[pos] == "{":
                d, q = 1, pos + 1
                while d and q < len(body):
                    d += {"{": 1, "}": -1}.get(body[q], 0)
                    q += 1
                val = body[pos + 1:q - 1]
            elif pos < len(body) and body[pos] == '"':
                q = body.index('"', pos + 1)
                val = body[pos + 1:q]
            else:
                val = re.match(r"[^,\n]*", body[pos:]).group(0)
            fields.setdefault(fm.group(1).lower(), re.sub(r"[{}]", "", " ".join(val.split())))
        fields["type_label"] = fields.pop("type", "")
        entries.append({**fields, "type": etype, "key": key})
        i = k


def names(s):
    out = []
    for n in [x.strip() for x in s.split(" and ") if x.strip()]:
        if "," in n:
            last, first = [x.strip() for x in n.split(",", 1)]
        else:
            parts = n.split()
            last, first = parts[-1], " ".join(parts[:-1])
        initials = " ".join(p[0] + "." for p in re.split(r"[\s-]+", first) if p and p[0].isalpha())
        out.append(f"{last}, {initials}".strip(", "))
    return "; ".join(out)


def cite(e):
    esc = html.escape
    authors = [a.strip() for a in e.get("author", "").split(" and ") if a.strip()]
    who = "; ".join(esc(a) for a in authors)
    if not authors and e.get("editor"):
        who = "; ".join(esc(a.strip()) for a in e["editor"].split(" and ")) + " (Hrsg.)"
    if e.get("status"):
        out = f"<em class=\"pub__status\">{esc(e['status'])}:</em> {who}: <span class=\"pub__title\">{esc(e.get('title', ''))}</span>"
    else:
        out = f"{who} ({esc(e.get('year', 'o. J.'))}): <span class=\"pub__title\">{esc(e.get('title', ''))}</span>"
    if e.get("details"):
        out += ", " + esc(e["details"])
    return out.rstrip(".") + "."


def pub_item(e, show_year=True):
    cat, label = TYPES.get(e["type"], TYPES["misc"])
    ph = "platzhalter" in e.get("note", "").lower()
    key = "schluessel" in e.get("keywords", "").lower()
    links = []
    if e.get("doi"):
        links.append(f'<a href="https://doi.org/{html.escape(e["doi"])}" target="_blank" rel="noopener">DOI</a>')
    if e.get("infourl"):
        lab = "Katalogeintrag (DNB) ↗" if "dnb.de" in e["infourl"] else "Details zur Publikation ↗"
        links.append(f'<a href="{html.escape(e["infourl"])}" target="_blank" rel="noopener">{lab}</a>')
    if e.get("url"):
        lab = "Volltext (PDF) ↗" if e["url"].lower().endswith(".pdf") else "Volltext ↗"
        links.append(f'<a href="{html.escape(e["url"])}" target="_blank" rel="noopener">{lab}</a>')
    cls = "pub" + (" placeholder" if ph else "") + (" pub--key" if key else "")
    return (f'        <li class="{cls}" data-cat="{cat}"><span class="yr{'' if show_year else ' yr--rep'}">{html.escape(e.get("year", "")) if show_year else ""}</span>'
            f'<span class="cite">{cite(e)}'
            + (f'<span class="pub__links">{"".join(links)}</span>' if links else "") + '</span></li>')


def sort_key(e):
    y = e.get("year", "0")
    return (0 if y.isdigit() else 1, y)


def pubs_html(entries, mode):
    if mode == "neueste":
        sel = sorted(entries, key=sort_key, reverse=True)[:3]
        rows = []
        for e in sel:
            pre = f'<em>{html.escape(e["status"])}</em> | ' if e.get("status") else ""
            rows.append(f'            <li><span class="mini__yr">{html.escape(e.get("year", ""))}</span><span>{pre}{html.escape(e.get("title", "").split(":")[0].split(" – ")[0])}</span></li>')
        return '          <ul class="mini-pubs">\n' + "\n".join(rows) + "\n          </ul>"
    if mode == "buch":
        cards = []
        for e in [x for x in entries if "buchprojekt" in x.get("keywords", "").lower()]:
            t = html.escape(e.get("shorttitle") or e.get("title", ""))
            sub = f'<p class="book__sub">{html.escape(e["subtitle"])}</p>' if e.get("subtitle") else ""
            meta = f'<p class="book__meta">{html.escape(e["venue"])}</p>' if e.get("venue") else ""
            cards.append(f'          <article class="book"><h3 class="book__t">{t}</h3>{sub}{meta}</article>')
        return "\n".join(cards)
    if mode == "schluessel":
        sel = sorted([e for e in entries if "schluessel" in e.get("keywords", "").lower()], key=sort_key, reverse=True)
        rows = []
        for e in sel:
            t = html.escape(e.get("shorttitle") or e.get("title", ""))
            v = f'<p class="kw__v">{html.escape(e["venue"])}</p>' if e.get("venue") else ""
            lk = ""
            if e.get("url"):
                lab = "Volltext (PDF) ↗" if e["url"].lower().endswith(".pdf") else "Volltext ↗"
                lk = f'<p class="kw__l"><a href="{html.escape(e["url"])}" target="_blank" rel="noopener">{lab}</a></p>'
            rows.append(f'            <li><span class="kw__yr">{html.escape(e.get("year", ""))}</span><div><h3 class="kw__t">{t}</h3>{v}{lk}</div></li>')
        return '          <ol class="keyworks">\n' + "\n".join(rows) + "\n          </ol>"
    if mode == "auswahl":
        sel = sorted([e for e in entries if "schluessel" in e.get("keywords", "").lower()], key=sort_key, reverse=True)
        return '      <ul class="publist">\n' + "\n".join(pub_item(e) for e in sel) + "\n      </ul>"
    # Geplante Werke (Feld status) erscheinen nur im Buchbereich, nicht im Verzeichnis
    items = sorted([e for e in entries if not e.get("status")], key=sort_key, reverse=True)
    out, prev = [], None
    for e in items:
        out.append(pub_item(e, e.get("year") != prev))
        prev = e.get("year")
    return '      <ol class="publist publist--all" reversed>\n' + "\n".join(out) + "\n      </ol>"


# ---------------------------------------------------------------- Prüfung & Sitemap
def check_links(files):
    bad = []
    for f in files:
        for href in re.findall(r'(?:href|src)="([^"]+)"', (ROOT / f).read_text(encoding="utf-8")):
            if re.match(r"(https?:|mailto:|tel:|data:|#)", href):
                continue
            target = href.split("#")[0].split("?")[0]
            if target and not (ROOT / target).exists():
                bad.append(f"{f}: {href}")
    return bad


def build():
    bib = parse_bib((ROOT / "_src" / "publikationen.bib").read_text(encoding="utf-8"))
    written, indexable = [], []
    for src in sorted(PAGES.glob("*.html")):
        text = src.read_text(encoding="utf-8")
        m = re.match(r"<!--meta (.*?) -->\n", text)
        if not m:
            raise SystemExit(f"Keine meta-Zeile in {src.name}")
        meta = json.loads(m.group(1))
        body = text[m.end():]
        body = body.replace("<!--PUBLIKATIONEN:alle-->", pubs_html(bib, "alle"))
        body = body.replace("<!--PUBLIKATIONEN:auswahl-->", pubs_html(bib, "auswahl"))
        body = body.replace("<!--PUBLIKATIONEN:buch-->", pubs_html(bib, "buch"))
        body = body.replace("<!--PUBLIKATIONEN:schluessel-->", pubs_html(bib, "schluessel"))
        body = body.replace("<!--PUBLIKATIONEN:neueste-->", pubs_html(bib, "neueste"))
        out = head(meta) + header(meta.get("nav", "")) + body + FOOTER
        (ROOT / meta["file"]).write_text(out, encoding="utf-8")
        written.append(meta["file"])
        if not meta.get("noindex"):
            indexable.append(meta["file"])
        print("erzeugt:", meta["file"])
    urls = "\n".join(f"  <url><loc>{SITE_URL}/{'' if f == 'index.html' else f}</loc></url>" for f in indexable)
    (ROOT / "sitemap.xml").write_text(f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n{urls}\n</urlset>\n', encoding="utf-8")
    (ROOT / "robots.txt").write_text(f"User-agent: *\nAllow: /\nDisallow: /_src/\n\nSitemap: {SITE_URL}/sitemap.xml\n", encoding="utf-8")
    print("erzeugt: sitemap.xml, robots.txt")
    # Wartungsmodus: Liegt im Hauptordner die Datei WARTUNG, zeigen alle Seiten die Wartungsseite.
    # Das wirkt auch bei Hostern, die keinen Build-Schritt ausführen. Zum Beenden: WARTUNG löschen
    # und den Build erneut ausführen – dann werden alle Seiten normal erzeugt.
    if (ROOT / "WARTUNG").exists():
        page = (ROOT / "wartung.html").read_text(encoding="utf-8")
        for f in written:
            (ROOT / f).write_text(page, encoding="utf-8")
        (ROOT / "robots.txt").write_text("User-agent: *\nDisallow: /\n", encoding="utf-8")
        print("WARTUNGSMODUS: Alle Seiten zeigen die Wartungsseite.")
        return
    bad = check_links(written)
    print(f"{len(bib)} Publikationen eingelesen.")
    if bad:
        print("DEFEKTE INTERNE LINKS:\n  " + "\n  ".join(bad))
        raise SystemExit(1)
    print("Linkprüfung: keine defekten internen Links.")


if __name__ == "__main__":
    build()
