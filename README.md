# Website Prof. Dr. René R. Schleus

Statische Website ohne Datenbank und ohne CMS. Für die Veröffentlichung werden die HTML-Dateien und der Ordner `assets/` hochgeladen.

## Seiten
- `index.html`: Startseite mit Überblick
- `ueber-mich.html`: Profil und Vita
- `themen-forschung.html`: Themenfelder, Dissertation, Konferenzen, Publikationen
- `lehre.html`: Professur und Lehrstationen
- `vortraege.html`: Vorträge und Keynotes
- `research-sparring.html`: Angebot Research-Sparring
- `kontakt.html`: Kontaktformular und Kontaktwege (`kontakt.html#vortrag` bzw. `#sparring` wählt das Anliegen vor)
- `impressum.html`, `datenschutz.html`: Rechtstexte (Entwürfe mit Platzhaltern)

## Bearbeiten
Die Seiten werden aus `_src/pages/` erzeugt. Kopf, Navigation und Fußzeile stehen nur in `_src/build.py`.
Nach einer Änderung im Ordner der Website ausführen:

    python3 _src/build.py

Der Ordner `_src/` muss nicht mit hochgeladen werden.

Platzhalter sind im Browser gestrichelt kupferfarben markiert und im Code mit `placeholder` gekennzeichnet.
