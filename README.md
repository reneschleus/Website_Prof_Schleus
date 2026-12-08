# Website Prof. Dr. René R. Schleus

Statische Website ohne Datenbank und ohne CMS. Für die Veröffentlichung werden die HTML-Dateien und der Ordner `assets/` hochgeladen.

## Seiten
- `index.html`: Startseite mit Überblick
- `ueber-mich.html`: Profil und Vita
- `themen-forschung.html`: Themenfelder, Dissertation, Konferenzen, ausgewählte Publikationen
- `publikationen.html`: vollständiges, filterbares Publikationsverzeichnis
- `lehre.html`: Professur und Lehrstationen
- `vortraege.html`: Vorträge und Keynotes, Bereich für Veranstalter & Presse (Biografien, Pressefotos)
- `research-sparring.html`: Angebot Research-Sparring
- `kontakt.html`: Kontaktformular und Kontaktwege (`kontakt.html#vortrag` bzw. `#sparring` wählt das Anliegen vor)
- `impressum.html`, `datenschutz.html`: Rechtstexte (Entwürfe mit Platzhaltern)

## Bearbeiten
Die Seiten werden aus `_src/pages/` erzeugt. Kopf, Navigation und Fußzeile stehen nur in `_src/build.py`.
Nach einer Änderung im Ordner der Website ausführen:

    python3 _src/build.py

Dabei werden auch `sitemap.xml` und `robots.txt` erzeugt und alle internen Links geprüft.
Die Domain wird in `_src/build.py` unter `SITE_URL` eingetragen.

**Neue Publikation:** Eintrag in `_src/publikationen.bib` ergänzen (z. B. BibTeX-Export aus Google Scholar oder ORCID),
dann den Build ausführen. Mit `keywords = {schluessel}` erscheint sie zusätzlich als Auswahl auf der Forschungsseite.

Der Ordner `_src/` muss nicht mit hochgeladen werden.

Platzhalter sind im Browser gestrichelt kupferfarben markiert und im Code mit `placeholder` gekennzeichnet.

## Veröffentlichen über einen Hoster mit GitHub-Anbindung
Die Website braucht keine Abhängigkeiten. Für Hoster, die eine `package.json` erwarten:

- Build-Befehl: `npm run build`
- Ausgabe-/Veröffentlichungsordner: `dist`
- Nur falls der Hoster eine laufende Node.js-App verlangt: Startbefehl `npm start` (Node 18 oder neuer)

## Wartungsmodus
Während des Wartungsmodus zeigt die Website auf allen Seiten `wartung.html` (mit Kontaktdaten).

- **Als Node.js-App bei Hostinger:** In den Einstellungen der App die Umgebungsvariable `WARTUNG` mit Wert `1` setzen und die App neu starten. Zum Beenden die Variable löschen und neu starten. Die Seite antwortet dann mit Status 503 („vorübergehend nicht verfügbar“), Suchmaschinen werten sie nicht ab.
- **Als statische Website:** Eine leere Datei namens `WARTUNG` im Hauptordner des Repositorys anlegen und neu veröffentlichen. Zum Beenden die Datei löschen und neu veröffentlichen.
