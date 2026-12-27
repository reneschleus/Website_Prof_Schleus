# Website Prof. Dr. René R. Schleus

Statische Website (HTML, CSS, etwas JavaScript) ohne Datenbank und ohne CMS.
Hostinger veröffentlicht den Hauptordner dieses Repositorys direkt; ein Build-Schritt auf dem Server ist nicht nötig.

## Seiten
- `index.html`: Startseite
- `ueber-mich.html`: Profil, Mission, Marktforschung für die Praxis, Methodische Expertise, akademische Arbeit, Meilensteine, Rufe und Berufungen, Fachliche Mitgliedschaften
- `themen-forschung.html`: Forschungsschwerpunkte, Dissertation, Konferenzen, Kooperationen (Logo-Matrix)
- `publikationen.html`: Buchprojekt, ausgewählte wissenschaftliche Arbeiten, chronologisches Verzeichnis
- `lehre.html`: Professur, Lehrstationen, Lehrveranstaltungen, Abschlussarbeiten
- `vortraege.html`: Keynotes, Bereich für Veranstalter und Presse (Biografien, Pressefotos)
- `research-sparring.html`: Angebot Research-Sparring
- `medien.html`: „Im Fokus der Medien“ (drei Berichte), ausgewählte Medienberichte nach Jahren (mit Sprungleiste nach Zeiträumen; neue Zeiträume über die `id` am jeweils jüngsten Jahrgang) und Pressematerial (Menüpunkt „Medien“ vor „Kontakt“)
- `_src/bausteine/pressematerial.html`: Biografien, Pressefotos und Vita – gemeinsamer Baustein für `vortraege.html` und `medien.html` (Platzhalter `<!--BAUSTEIN:pressematerial-->`); Änderungen nur hier vornehmen
- `en.html`: englische Kurzseite (meta `"lang": "en"`, `"hreflang"`-Paar mit `ueber-mich.html`; Kopf und Fuß bleiben deutsch und sind mit `lang="de"` ausgezeichnet). Bei inhaltlichen Änderungen auf „Über mich“ hier mitpflegen.
- `kontakt.html`: Kontaktwege und Kontaktformular (`kontakt.html#vortrag`, `#sparring`, `#forschung`, `#lehre`, `#presse`, `#allgemein` wählen das Anliegen vor)
- `impressum.html`, `datenschutz.html`: Rechtstexte
- `wartung.html`: Wartungsseite
- `404.html`: Fehlerseite für nicht vorhandene Adressen (`.htaccess`: `ErrorDocument 404`); verweist mit wurzelbezogenen Pfaden (`/assets/…`), damit sie unter jeder Adresse gestaltet erscheint (meta `"absolute": true`)

## Bearbeiten
Die Seiten werden aus `_src/pages/` erzeugt. Kopf, Navigation und Fußzeile stehen nur in `_src/build.py`.
Nach jeder Änderung im Hauptordner ausführen:

    python3 _src/build.py

Dabei werden auch `sitemap.xml` und `robots.txt` erzeugt und alle internen Links geprüft.

**Neue Publikation:** Eintrag in `_src/publikationen.bib` ergänzen und den Build ausführen.
Welche Felder ausgewertet werden, steht am Anfang der Datei
(`keywords = {schluessel}` → „Ausgewählte wissenschaftliche Arbeiten“, `keywords = {buchprojekt}` → „Aktuelles Buchprojekt“,
`status = {In Planung}` → nicht im Verzeichnis).

Platzhalter für noch fehlende Angaben werden mit `<span class="placeholder">…</span>` markiert und im Browser gestrichelt hervorgehoben.

## Suchmaschinen und KI-Systeme
- `sitemap.xml` (mit Änderungsdatum je Seite) und `robots.txt` (mit Content-Signal) erzeugt der Build.
- `llms.txt` fasst die Website für KI-Systeme zusammen (ohne BOM, beginnt mit `# `). Neue Seiten dort von Hand ergänzen.
- Favicon: `favicon.ico` sowie `assets/img/favicon-192.png`, `favicon-512.png`, `apple-touch-icon.png`, `site.webmanifest`.

## Kontaktformular
`kontakt-senden.php` nimmt das Formular entgegen und leitet es per E-Mail an r.schleus@schleus.com weiter
(Absender: Postfach formular@schleus.com, Antwortadresse: die anfragende Person). Es wird nichts auf dem Server gespeichert.
Versand per SMTP über smtp.hostinger.com mit Anmeldung am Postfach formular@schleus.com. Die Zugangsdaten stehen
nicht im Repository, sondern in `kontakt-smtp.php` eine Ebene oberhalb des Webordners (`public_html`) auf dem Server:

    <?php return ['host' => 'smtp.hostinger.com', 'port' => 465, 'secure' => 'ssl',
                  'user' => 'formular@schleus.com', 'pass' => '…'];

Fehlt diese Datei, nutzt das Skript die einfache PHP-Mailfunktion (bei Hostinger unzuverlässig).
Spam-Schutz: verstecktes Fangfeld und Mindest-Ausfüllzeit. Ist das Skript nicht erreichbar, öffnet `assets/site.js`
ersatzweise das E-Mail-Programm mit vorausgefüllter Nachricht.
Je nach Anliegen blendet das Formular freiwillige Zusatzfelder ein (Vortrag: Termin, Ort, Art, Teilnehmende;
Research-Sparring: Thema, Stand, Zeitrahmen; Presse: Medium, Format, Redaktionsschluss). Die Felder stehen als
`<fieldset class="form__ctx" data-for="…">` in `kontakt.html`, ihre Bezeichnungen für die E-Mail in `KONTEXT`
(`kontakt-senden.php`). Ein Redaktionsschluss erscheint zusätzlich im Betreff. Pflichtfelder prüft `assets/site.js`
beim Absenden und zeigt die Meldungen direkt am Feld.

## Druckfassung
`@media print` am Ende von `assets/style.css`: dunkle Schrift auf Weiß, ohne Menü, Buttons und Formular,
Kontaktzeile am Seitenende, Linkziele externer Links in Klammern.

## Wartungsmodus
- **Einschalten:** leere Datei `WARTUNG` im Hauptordner anlegen, `python3 _src/build.py` ausführen, committen und pushen,
  in hPanel neu veröffentlichen. Alle Seiten zeigen dann `wartung.html`, Suchmaschinen werden ausgesperrt,
  das Kontaktformular nimmt keine Nachrichten an.
- **Ausschalten:** Datei `WARTUNG` löschen, Build ausführen, committen, pushen und neu veröffentlichen.

## Ausweichlösung für Hoster mit Node.js
`package.json` und `scripts/` sind nur für Hoster gedacht, die eine Node.js-Anwendung erwarten
(`npm run build` kopiert die Website nach `dist/`, `npm start` startet einen einfachen Server;
dort Wartungsmodus über die Umgebungsvariable `WARTUNG=1`). Das Kontaktformular braucht PHP und
fällt dort automatisch auf das E-Mail-Programm zurück.

## Digitale Visitenkarte

`assets/Schleus_Visitenkarte.vcf` (vCard 3.0, UTF-8, Zeilenenden CRLF, Profilbild eingebettet) wird auf der Kontaktseite zum Download angeboten. Bei geänderten Kontaktdaten diese Datei mit anpassen (Telefon, Adresse, E-Mail stehen auch in Impressum und Kontaktseite). `.htaccess` liefert `.vcf` als `text/vcard` mit UTF-8 aus.

## Strukturierte Daten (JSON-LD)

Erzeugt `_src/build.py`: Startseite mit WebSite, Person und Organization (SMF); weitere Seiten über das meta-Feld `"schema"`: `profil` (ProfilePage, Über mich), `vortraege` (Service mit Vortragsthemen aus `"talks"`), `sparring` (Service), `publikationen` (Liste aller veröffentlichten Werke aus `publikationen.bib`, automatisch). `llms.txt` ohne BOM speichern, damit sie mit „# “ beginnt.

## Vorschaubild beim Teilen

`assets/img/og.jpg` (1200 × 630) erscheint als Vorschau, wenn Links zur Website geteilt werden. Vorlage: `_src/og-bild.html` (Porträt links, Name und Zeilen rechts auf Navy). Nach Änderungen das Bild neu erzeugen; `build.py` hängt automatisch eine Versionskennung an.

## Weiterleitungen (.htaccess)
Neben HTTPS/www: `/apple-touch-icon*.png` und `/favicon.png` liefern die Symbole aus `assets/img/`; `/home` und `/index` leiten auf die Startseite, Kurzadressen ohne `.html` (z. B. `/ueber-mich`) auf die passende Seite. Nicht vorhandene Adressen zeigen `404.html`.

## Stilprüfung (gegen KI-Floskeln)
`_src/stilliste.txt` enthält Satzmuster und Wörter, die auf der Website vermieden werden sollen (z. B. „nicht nur …, sondern auch“, „fundiert“, „ganzheitlich“, Superlative). Jeder Build prüft den Fließtext aller Seiten dagegen und gibt Fundstellen mit Hinweis aus; er bricht dabei nicht ab. Ausgenommen sind Zitate, Titel von Medienberichten, Vorträgen und Publikationen sowie `en.html`, Impressum, Datenschutz und Fehlerseite. Zusätzlich meldet die Prüfung Seiten mit auffällig vielen Gedankenstrichen (mehr als 12 je 1.000 Wörter). Neue Muster einfach in der Liste ergänzen (Format: `Muster | Hinweis`, regulärer Ausdruck). Bewusst gewollte Stellen stehen als `ausnahme: Datei | Textstelle` am Ende der Liste; ändert sich der Text, meldet die Prüfung die Ausnahme als veraltet.
Faustregeln für neue Texte: Könnte der Satz auf jeder Beraterwebsite stehen? Dann konkretisieren (Zahl, Name, Jahr, Beispiel) oder streichen. Würde man ihn im Gespräch genau so sagen?

## Gestaltungsdetails (automatisch beim Build bzw. per Skript)
- **Datenpunkt:** Der Schlusspunkt jeder Seitenüberschrift (H1) wird zum kupferfarbenen Quadrat (`.dp`), fest mit dem letzten Wort verbunden (`.dp-w`). Für Bildschirmleser bleibt es ein Punkt. Weitere Stellen: Name in Kopf- und Fußzeile, Lesefortschritt. Bewusst nicht weiter ausbauen.
- **Textlinks:** Ein Pfeil am Ende eines `.textlink` (→ ↗ ↓ ↑) wird automatisch als `.tl-arr` ausgezeichnet und läuft beim Überfahren mit; der Link wird kupferfarben. Das letzte Wort und der Pfeil stehen zusammen in `.tl-w` (kein Umbruch dazwischen); längere Linktexte daher mit normalem Leerzeichen dort, wo umbrochen werden darf.
- **Namenslisten** (`.clients-line`): Einträge werden beim Build als `.cl-item` ausgezeichnet; Desktop mit „|“, Tablet zweispaltig, Smartphone untereinander.
- **Lesefortschritt:** `assets/site.js` blendet unter der Kopfzeile eine 1-px-Linie mit Datenpunkt ein, nur auf Seiten ab etwa drei Bildschirmhöhen, nicht auf Startseite (`.hero`) und Rechtstexten (`.legal`).
- **Menü-Schalter (bis 1060 px):** Wort „Menü“ plus Burger-Icon (`.nav-toggle__icon`, drei Striche, beim Öffnen ein ×), Tippfläche mindestens 44 × 44 px. Das Wort bleibt beim Öffnen gleich (sonst Umbruch des Namens bei 360 px); unter 360 px nur das Icon, das Wort bleibt für Bildschirmleser erhalten.
- **Gezielter Umbruch:** `<br class="br-wide">` wirkt nur ab 1200 px Breite.
