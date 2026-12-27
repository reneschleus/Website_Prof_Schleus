#!/usr/bin/env python3
"""Erzeugt die HTML-Seiten der Website aus _src/pages/*.html.

Jede Quelldatei beginnt mit einer Zeile  <!--meta {...} -->  (Titel, Beschreibung,
Menüpunkt). Kopf, Navigation und Fußzeile stehen nur hier und sind dadurch auf
allen Seiten identisch.

Aufruf (im Ordner der Website):  python3 _src/build.py
Die erzeugten Dateien liegen danach direkt im Hauptordner und werden so hochgeladen.
"""
import datetime, hashlib, html, json, pathlib, re, subprocess

ROOT = pathlib.Path(__file__).resolve().parent.parent
PAGES = ROOT / "_src" / "pages"


def lastmod(*paths):
    """Datum der letzten inhaltlichen Änderung laut Versionsgeschichte (für die Sitemap)."""
    dates = []
    for p in paths:
        try:
            d = subprocess.run(["git", "log", "-1", "--format=%cs", "--", str(p)], cwd=ROOT,
                               capture_output=True, text=True, timeout=10).stdout.strip()
        except Exception:
            d = ""
        if d:
            dates.append(d)
    return max(dates) if dates else datetime.date.today().isoformat()


def ver(path):
    """Kurzer Inhalts-Hash als Versionskennung: Nach jeder Änderung laden Browser die Datei neu."""
    return hashlib.md5((ROOT / path).read_bytes()).hexdigest()[:8]

# Basisadresse der Website (für Sitemap und kanonische Links)
SITE_URL = "https://www.schleus.com"

NAV = [
    ("ueber-mich", "ueber-mich.html", "Über mich"),
    ("themen-forschung", "themen-forschung.html", "Forschung"),
    ("publikationen", "publikationen.html", "Publikationen"),
    ("lehre", "lehre.html", "Lehre"),
    ("vortraege", "vortraege.html", "Vorträge"),
    ("research-sparring", "research-sparring.html", "Research-Sparring"),
    ("medien", "medien.html", "Medien"),
]

LINKEDIN = "https://www.linkedin.com/in/prof-dr-ren%C3%A9-r-schleus-851a66130"
FHDW = "https://www.fhdw-hannover.de/fhdw-hannover-prof-dr-rene-r-schleus/"
SMF = "https://www.schleus-mafo.de/"

PERSON_ID = SITE_URL + "/#person"
SMF_ID = SITE_URL + "/#smf"


def ld(obj):
    """JSON-LD-Block für den <head>."""
    return ('  <script type="application/ld+json">\n'
            + json.dumps(obj, ensure_ascii=False, indent=2) + "\n  </script>\n")


# Startseite: Website, Person und SMF als Organisation
JSONLD = ld({
    "@context": "https://schema.org",
    "@type": "WebSite",
    "@id": SITE_URL + "/#website",
    "name": "Prof. Dr. René R. Schleus",
    "alternateName": ["René R. Schleus"],
    "url": SITE_URL + "/",
    "publisher": {"@id": PERSON_ID},
}) + ld({
    "@context": "https://schema.org",
    "@type": "Person",
    "@id": PERSON_ID,
    "name": "René R. Schleus",
    "url": SITE_URL + "/",
    "email": "mailto:r.schleus@schleus.com",
    "honorificPrefix": "Prof. Dr.",
    "jobTitle": "Professor für Allgemeine Betriebswirtschaftslehre mit Schwerpunkt Management, Business Analytics und Statistik",
    "worksFor": [
        {"@type": "CollegeOrUniversity", "name": "Fachhochschule für die Wirtschaft (FHDW) Hannover", "url": FHDW},
        {"@id": SMF_ID},
    ],
    "alumniOf": [
        {"@type": "CollegeOrUniversity", "name": "Freie Universität Berlin"},
        {"@type": "CollegeOrUniversity", "name": "Universität Augsburg"},
    ],
    "address": {"@type": "PostalAddress", "addressLocality": "Hannover", "addressCountry": "DE"},
    "memberOf": [
        {"@type": "Organization", "name": "Berufsverband Deutscher Markt- und Sozialforscher e. V. (BVM)"},
        {"@type": "Organization", "name": "Arbeitsgemeinschaft für Marketing (AfM)"},
    ],
    "knowsAbout": [
        "Marktforschung", "Empirische Sozialforschung", "Client Listening", "Customer Insights",
        "Kundenrückgewinnung", "Professional Service Firms", "Finanzmarktforschung", "Befragung institutioneller Investoren",
        "Business Analytics", "Statistik", "Strukturgleichungsmodelle", "Predictive Analytics", "Uplift-Modellierung",
        "Evidenzbasiertes Management", "Thought-Leadership-Studien",
    ],
    "sameAs": [LINKEDIN, FHDW, SMF],
}) + ld({
    "@context": "https://schema.org",
    "@type": "Organization",
    "@id": SMF_ID,
    "name": "SMF Schleus Marktforschung GmbH",
    "url": SMF,
    "foundingDate": "2007",
    "founder": {"@id": PERSON_ID},
    "telephone": "+49 511 53420000",
    "address": {"@type": "PostalAddress", "streetAddress": "Lister Straße 19", "postalCode": "30163",
                "addressLocality": "Hannover", "addressCountry": "DE"},
})

PERSON_REF = {"@type": "Person", "@id": PERSON_ID, "name": "René R. Schleus", "honorificPrefix": "Prof. Dr."}

BIB_TYPES = {"article": "ScholarlyArticle", "inproceedings": "ScholarlyArticle", "book": "Book",
             "incollection": "Chapter", "phdthesis": "Thesis"}


def person_list(field):
    out = []
    for n in [a.strip() for a in field.split(" and ") if a.strip()]:
        last, _, first = n.partition(",")
        name = (first.strip() + " " + last.strip()).strip()
        out.append(PERSON_REF if last.strip() == "Schleus" else {"@type": "Person", "name": name})
    return out


def page_jsonld(meta, bib):
    """Zusätzliche strukturierte Daten je Seite (meta-Feld „schema“)."""
    kind = meta.get("schema")
    url = SITE_URL + "/" + meta["file"]
    if kind == "profil":
        return ld({"@context": "https://schema.org", "@type": "ProfilePage", "url": url,
                   "name": meta["title"], "inLanguage": meta.get("lang", "de"), "mainEntity": PERSON_REF})
    if kind in ("vortraege", "sparring"):
        svc = {"@context": "https://schema.org", "@type": "Service", "url": url,
               "name": "Vorträge und Keynotes" if kind == "vortraege" else "Research-Sparring",
               "description": meta["description"], "provider": PERSON_REF,
               "areaServed": {"@type": "Country", "name": "Deutschland"}, "availableLanguage": "de"}
        if kind == "vortraege":
            svc["serviceType"] = "Keynote, Fachvortrag, Impulsvortrag"
            svc["hasOfferCatalog"] = {"@type": "OfferCatalog", "name": "Vortragsthemen", "itemListElement": [
                {"@type": "Offer", "itemOffered": {"@type": "Service", "name": t}} for t in meta.get("talks", [])]}
        else:
            svc["serviceType"] = "Methodische Beratung zu Studienkonzepten und Untersuchungsergebnissen"
        return ld(svc)
    if kind == "publikationen":
        works = []
        for e in [e for e in bib if not e.get("status")]:
            w = {"@type": BIB_TYPES.get(e["type"], "CreativeWork"), "name": e.get("title", "")}
            if e.get("author"):
                w["author"] = person_list(e["author"])
            if e.get("editor"):
                w["editor"] = person_list(e["editor"])
            if e.get("year"):
                w["datePublished"] = e["year"]
            if e.get("details"):
                w["description"] = e["details"]
            links = [x for x in (("https://doi.org/" + e["doi"]) if e.get("doi") else None,
                                 e.get("url"), e.get("infourl")) if x]
            if links:
                w["url"] = links[0]
            works.append(w)
        return ld({"@context": "https://schema.org", "@type": "CollectionPage", "url": url,
                   "name": meta["title"], "about": PERSON_REF,
                   "mainEntity": {"@type": "ItemList", "numberOfItems": len(works),
                                  "itemListElement": [{"@type": "ListItem", "position": i + 1, "item": w}
                                                      for i, w in enumerate(works)]}})
    return ""


def head(meta, extra=""):
    t = html.escape(meta["title"])
    d = html.escape(meta["description"])
    out = f"""<!DOCTYPE html>
<html lang="{meta.get('lang', 'de')}">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{t}</title>
  <meta name="description" content="{d}">
  <link rel="canonical" href="{SITE_URL}/{'' if meta['file'] == 'index.html' else meta['file']}">
"""
    if meta.get("noindex"):
        out += '  <meta name="robots" content="noindex, follow">\n'
    # Sprachfassungen (Über mich ↔ englische Kurzseite)
    for lang, f in meta.get("hreflang", {}).items():
        out += f'  <link rel="alternate" hreflang="{lang}" href="{SITE_URL}/{f}">\n'
    if meta.get("hreflang"):
        out += f'  <link rel="alternate" hreflang="x-default" href="{SITE_URL}/{meta["hreflang"]["de"]}">\n'
    out += f"""  <meta name="author" content="Prof. Dr. René R. Schleus">
  <meta property="og:type" content="profile">
  <meta property="og:title" content="{t}">
  <meta property="og:description" content="{d}">
  <meta property="og:image" content="{SITE_URL}/assets/img/og.jpg?v={ver('assets/img/og.jpg')}">
  <meta property="og:image:width" content="1200">
  <meta property="og:image:height" content="630">
  <meta property="og:image:alt" content="Prof. Dr. René R. Schleus – Professor, Consultant, Speaker. Research &amp; Marketing für die Rechts-, Steuer- und Finanzbranche">
  <meta property="og:url" content="{SITE_URL}/{'' if meta['file'] == 'index.html' else meta['file']}">
  <meta property="og:locale" content="{'en_GB' if meta.get('lang') == 'en' else 'de_DE'}">
  <meta property="og:site_name" content="Prof. Dr. René R. Schleus">
  <meta name="theme-color" content="#21405a">
  <link rel="preload" href="assets/fonts/roboto-latin-900-normal.woff2" as="font" type="font/woff2" crossorigin>
  <link rel="preload" href="assets/fonts/roboto-latin-300-normal.woff2" as="font" type="font/woff2" crossorigin>
  <link rel="stylesheet" href="assets/style.css?v={ver('assets/style.css')}">
  <link rel="icon" href="favicon.ico?v={ver('favicon.ico')}" sizes="48x48">
  <link rel="icon" href="assets/img/favicon-192.png?v={ver('assets/img/favicon-192.png')}" type="image/png" sizes="192x192">
  <link rel="apple-touch-icon" href="assets/img/apple-touch-icon.png?v={ver('assets/img/apple-touch-icon.png')}">
  <link rel="manifest" href="site.webmanifest">
"""
    if meta.get("jsonld"):
        out += JSONLD
    return out + extra + "</head>\n"


def header(active):
    items = []
    for key, href, label in NAV:
        cur = ' aria-current="page"' if key == active else ""
        items.append(f'        <li><a href="{href}"{cur}>{label}</a></li>')
    cur = ' aria-current="page"' if active == "kontakt" else ""
    items.append(f'        <li><a class="nav__cta" href="kontakt.html"{cur}>Kontakt</a></li>')
    return f"""<body id="top">
<a class="skip" href="#main">Zum Inhalt springen</a>

<header class="site-head">
  <div class="wrap">
    <a class="brand" href="index.html">
      <span class="brand__name">Prof. Dr. René R. Schleus</span>
      <span class="brand__role">Professor | Consultant | Speaker</span>
    </a>
    <button class="nav-toggle" type="button" aria-expanded="false" aria-controls="nav"><span class="nav-toggle__label">Menü</span><span class="nav-toggle__icon" aria-hidden="true"></span></button>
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
        <li><a href="medien.html">Medien</a></li>
        <li><a href="kontakt.html">Kontakt</a></li>
      </ul>
    </div>
    <div class="site-foot__bottom">
      <ul>
        <li><a href="{LINKEDIN}" target="_blank" rel="noopener">LinkedIn<span aria-hidden="true">&nbsp;↗</span><span class="visually-hidden"> (externer Link)</span></a></li>
        <li><a href="{SMF}" target="_blank" rel="noopener">SMF<span aria-hidden="true">&nbsp;↗</span><span class="visually-hidden"> (externer Link)</span></a></li>
        <li><a href="{FHDW}" target="_blank" rel="noopener">FHDW<span aria-hidden="true">&nbsp;↗</span><span class="visually-hidden"> (externer Link)</span></a></li>
        <li><a href="en.html" lang="en" hreflang="en">English</a></li>
        <li><a href="impressum.html">Impressum</a></li>
        <li><a href="datenschutz.html">Datenschutz</a></li>
      </ul>
      <span>© <span id="year">2026</span></span>
    </div>
  </div>
</footer>

<script src="assets/site.js?v={ver('assets/site.js')}" defer></script>
</body>
</html>
"""


# ---------------------------------------------------------------- Publikationen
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
        fields.pop("type", None)  # BibTeX-Feld „type“ würde sonst den Eintragstyp überschreiben
        entries.append({**fields, "type": etype, "key": key})
        i = k


def cite(e):
    esc = html.escape
    authors = [a.strip() for a in e.get("author", "").split(" and ") if a.strip()]
    who = "; ".join(esc(a) for a in authors)
    if not authors and e.get("editor"):
        who = "; ".join(esc(a.strip()) for a in e["editor"].split(" and ")) + " (Hrsg.)"
    # Geplante Werke (status) erscheinen nicht im Verzeichnis, daher hier nur erschienene Titel
    out = f"{who} ({esc(e.get('year', 'o. J.'))}): <span class=\"pub__title\">{esc(e.get('title', ''))}</span>"
    if e.get("details"):
        out += ", " + esc(e["details"])
    return out.rstrip(".") + "."


def pub_item(e, show_year=True):
    links = []
    if e.get("doi"):
        links.append(f'<a href="https://doi.org/{html.escape(e["doi"])}" target="_blank" rel="noopener">DOI ↗</a>')
    if e.get("infourl"):
        lab = "Katalogeintrag (DNB) ↗" if "dnb.de" in e["infourl"] else "Details zur Publikation ↗"
        links.append(f'<a href="{html.escape(e["infourl"])}" target="_blank" rel="noopener">{lab}</a>')
    if e.get("url"):
        lab = "Volltext (PDF) ↗" if e["url"].lower().endswith(".pdf") else "Volltext ↗"
        links.append(f'<a href="{html.escape(e["url"])}" target="_blank" rel="noopener">{lab}</a>')
    yr = html.escape(e.get("year", "")) if show_year else ""
    return (f'        <li class="pub"><span class="yr{"" if show_year else " yr--rep"}">{yr}</span>'
            f'<span class="cite">{cite(e)}'
            + (f' <span class="pub__links">{" ".join(links)}</span>' if links else "") + '</span></li>')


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
            elif e.get("infourl"):
                lab = "Katalogeintrag (DNB) ↗" if "dnb.de" in e["infourl"] else "Details zur Publikation ↗"
                lk = f'<p class="kw__l"><a href="{html.escape(e["infourl"])}" target="_blank" rel="noopener">{lab}</a></p>'
            rows.append(f'            <li><span class="kw__yr">{html.escape(e.get("year", ""))}</span><div><h3 class="kw__t">{t}</h3>{v}{lk}</div></li>')
        return '          <ol class="keyworks">\n' + "\n".join(rows) + "\n          </ol>"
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
            target = href.split("#")[0].split("?")[0].lstrip("/")
            if target and not (ROOT / target).exists():
                bad.append(f"{f}: {href}")
    return bad


def baustein(m):
    """Gemeinsamen HTML-Baustein aus _src/bausteine/ einsetzen (Kommentarzeile am Anfang entfällt)."""
    text = (ROOT / "_src" / "bausteine" / f"{m.group(1)}.html").read_text(encoding="utf-8")
    return re.sub(r"\A<!--.*?-->\n", "", text, flags=re.S)


# ---------- Stilprüfung (Stilliste gegen KI-Floskeln) ----------
from html.parser import HTMLParser

STIL_SKIP_TAGS = {"blockquote", "script", "style", "code", "header", "footer", "nav"}
STIL_SKIP_CLASSES = ("media__t", "media__meta", "ref__t", "ref__m", "theses__t", "kw__t", "kw__v",
                     "pub", "cite", "visually-hidden", "clients-line", "logo-grid")


class _StilText(HTMLParser):
    """Sichtbarer Fließtext aus <main>, ohne Zitate, Titel und Namenslisten."""
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.stack, self.skip, self.inmain, self.parts = [], 0, 0, []

    def handle_starttag(self, tag, attrs):
        if tag in ("br", "img", "input", "meta", "link", "hr", "wbr", "source"):
            return
        a = dict(attrs)
        cls = a.get("class") or ""
        sk = (tag in STIL_SKIP_TAGS or any(c in cls.split() or cls.startswith(c + " ") for c in STIL_SKIP_CLASSES)
              or (a.get("lang") and not a["lang"].startswith("de")))
        self.stack.append((tag, sk))
        if tag == "main":
            self.inmain += 1
        if sk:
            self.skip += 1

    def handle_endtag(self, tag):
        while self.stack:
            t, sk = self.stack.pop()
            if sk:
                self.skip -= 1
            if t == "main":
                self.inmain -= 1
            if t == tag:
                break

    def handle_data(self, data):
        if self.inmain and not self.skip:
            self.parts.append(data)


def stilpruefung(files):
    regeln, ausnahmen = [], []
    for zeile in (ROOT / "_src" / "stilliste.txt").read_text(encoding="utf-8").splitlines():
        zeile = zeile.strip()
        if zeile.lower().startswith("ausnahme:") and " | " in zeile:
            datei, stelle = zeile.split(":", 1)[1].split(" | ", 1)
            ausnahmen.append((datei.strip(), stelle.strip()))
            continue
        if not zeile or zeile.startswith("#") or " | " not in zeile:
            continue
        muster, hinweis = zeile.split(" | ", 1)
        regeln.append((re.compile(muster.strip(), re.I), hinweis.strip()))
    treffer = 0
    for f in files:
        if f in ("en.html", "wartung.html", "impressum.html", "datenschutz.html", "404.html"):
            continue
        p = _StilText()
        p.feed((ROOT / f).read_text(encoding="utf-8"))
        text = re.sub(r"\s+", " ", " ".join(p.parts)).replace("\u00ad", "")
        gesehen = set()
        frei = [(m.start(), m.end()) for d, st in ausnahmen if d == f for m in re.finditer(re.escape(st), text)]
        genutzt = {st for d, st in ausnahmen if d == f and st in text}
        for d, st in ausnahmen:
            if d == f and st not in genutzt:
                print(f"  {f}: Ausnahme „{st}“ passt nicht mehr zum Text – in der Stilliste prüfen")
                treffer += 1
        for rx, hinweis in regeln:
            for m in rx.finditer(text):
                if m.start() in gesehen or any(a <= m.start() and m.end() <= b for a, b in frei):
                    continue
                gesehen.add(m.start())
                a, b = max(0, m.start() - 45), min(len(text), m.end() + 45)
                print(f"  {f}: „…{text[a:b].strip()}…“\n      → {hinweis}")
                treffer += 1
        woerter = len(text.split())
        striche = text.count(" – ")
        if woerter > 150 and striche * 1000 / woerter > 12:
            print(f"  {f}: {striche} Gedankenstriche auf {woerter} Wörter – Dichte prüfen")
            treffer += 1
    print(f"Stilprüfung: {treffer} Hinweis(e)." if treffer else "Stilprüfung: keine Hinweise.")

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
        body = body.replace("<!--PUBLIKATIONEN:buch-->", pubs_html(bib, "buch"))
        body = body.replace("<!--PUBLIKATIONEN:schluessel-->", pubs_html(bib, "schluessel"))
        body = body.replace("<!--PUBLIKATIONEN:neueste-->", pubs_html(bib, "neueste"))
        body = re.sub(r"<!--BAUSTEIN:([a-z-]+)-->\n?", baustein, body)
        out = head(meta, page_jsonld(meta, bib)) + header(meta.get("nav", "")) + body + FOOTER
        # Datenpunkt: Schlusspunkt der Seitenüberschrift (H1) als kupferfarbenes Quadrat wie im Namen
        # letztes Wort und Datenpunkt zusammenhalten, damit der Punkt nie allein in eine neue Zeile rutscht
        out = re.sub(r'(<h1>(?:(?!</h1>).)*?)([^\s<>]+)\.((?:</em>|</b>)*</h1>)', r'\1<span class="dp-w">\2<span class="dp"><span class="visually-hidden">.</span></span></span>\3', out, count=1, flags=re.S)
        # Textlinks: Pfeil am Ende als eigenes Element, damit er beim Überfahren dezent mitläuft
        ARR = {"→": "r", "↗": "ne", "↓": "d", "↑": "u"}
        def _tl(m):
            inner = m.group(2)
            if 'class="tl-arr' in inner:
                return m.group(0)
            inner2, n = re.subn(r'<span aria-hidden="true">([→↗↓↑])</span>',
                                lambda k: f'<span class="tl-arr tl-arr--{ARR[k.group(1)]}" aria-hidden="true">{k.group(1)}</span>', inner, count=1)
            if not n:
                inner2, n = re.subn(r'([→↗↓↑])(?!.*[→↗↓↑])',
                                    lambda k: f'<span class="tl-arr tl-arr--{ARR[k.group(1)]}" aria-hidden="true">{k.group(1)}</span>', inner, count=1, flags=re.S)
            # letztes Wort und Pfeil zusammenhalten, damit der Pfeil nie allein in eine neue Zeile rutscht
            inner2 = re.sub(r'(?:(?<=[\s>])|(?<=&nbsp;)|^)((?:(?!&nbsp;)[^\s<>])+)(&nbsp;|\s)?(<span class="tl-arr[^"]*" aria-hidden="true">.</span>)',
                            r'<span class="tl-w">\1\2\3</span>', inner2, count=1)
            return m.group(1) + inner2 + m.group(3)
        out = re.sub(r'(<a class="textlink[^"]*"[^>]*>)(.*?)(</a>)', _tl, out, flags=re.S)
        # Namenslisten (Auftraggeber/Veranstalter): Einträge einzeln auszeichnen, Trenner "|" separat
        def _cl(m):
            items = m.group(2).split("&nbsp;| ")
            body = '<span class="cl-sep">&nbsp;| </span>'.join(f'<span class="cl-item">{i}</span>' for i in items)
            return m.group(1) + body + m.group(3)
        out = re.sub(r'(<section class="clients-line"[^>]*>\s*<div class="wrap">\s*<p><span class="clients-line__lbl">.*?</span> )(.*?)(</p>)', _cl, out, flags=re.S)
        if meta.get("lang", "de") != "de":
            # Kopf, Sprunglink und Fuß bleiben deutsch: für Bildschirmleser als deutsch auszeichnen
            out = (out.replace('<a class="skip" href="#main">', '<a class="skip" href="#main" lang="de">')
                      .replace('<header class="site-head">', '<header class="site-head" lang="de">')
                      .replace('<footer class="site-foot">', '<footer class="site-foot" lang="de">'))
        if meta.get("absolute"):
            # Fehlerseite wird unter beliebigen Adressen ausgeliefert: relative Verweise auf die Wurzel beziehen
            out = re.sub(r'(href|src)="(?!https?:|mailto:|tel:|#|/)([^"]+)"', r'\1="/\2"', out)
        (ROOT / meta["file"]).write_text(out, encoding="utf-8")
        written.append(meta["file"])
        if not meta.get("noindex"):
            indexable.append(meta["file"])
        print("erzeugt:", meta["file"])
    def src_of(f):
        extra = [ROOT / "_src" / "publikationen.bib"] if f in ("publikationen.html", "index.html") else []
        return [PAGES / f] + extra
    urls = "\n".join(f"  <url><loc>{SITE_URL}/{'' if f == 'index.html' else f}</loc><lastmod>{lastmod(*src_of(f))}</lastmod></url>"
                     for f in indexable)
    (ROOT / "sitemap.xml").write_text(f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n{urls}\n</urlset>\n', encoding="utf-8")
    (ROOT / "robots.txt").write_text(
        "# Nutzung der Inhalte: Suche und KI-Antworten ja, Training von KI-Modellen nein\n"
        "User-agent: *\nContent-Signal: search=yes, ai-input=yes, ai-train=no\nAllow: /\nDisallow: /_src/\n\n"
        f"Sitemap: {SITE_URL}/sitemap.xml\n", encoding="utf-8")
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
    stilpruefung(written)


if __name__ == "__main__":
    build()
