<?php
/*
 * Kontaktformular: nimmt die Anfrage entgegen und leitet sie per E-Mail weiter.
 * Es wird nichts auf dem Server gespeichert. Absender ist das Postfach formular@schleus.com,
 * als Antwortadresse (Reply-To) wird die E-Mail-Adresse der anfragenden Person gesetzt.
 */

declare(strict_types=1);

date_default_timezone_set('Europe/Berlin');

const EMPFAENGER = 'r.schleus@schleus.com';
const ABSENDER   = 'formular@schleus.com';
const ABSENDER_NAME = 'Website schleus.com';
const ANLIEGEN = [
    'Vortrag / Keynote', 'Research-Sparring', 'Studienprojekt', 'Forschung / Kooperation',
    'Lehre / Hochschule', 'Presse / Interview', 'Allgemeine Anfrage',
];

$json = str_contains($_SERVER['HTTP_ACCEPT'] ?? '', 'application/json');

function antwort(bool $ok, string $text, int $code, bool $json): never
{
    http_response_code($code);
    if ($json) {
        header('Content-Type: application/json; charset=utf-8');
        echo json_encode(['ok' => $ok, 'message' => $text], JSON_UNESCAPED_UNICODE);
    } else {
        header('Location: kontakt.html?status=' . ($ok ? 'gesendet' : 'fehler') . '#contact-form', true, 303);
    }
    exit;
}

function feld(string $name, int $max): string
{
    $wert = trim((string)($_POST[$name] ?? ''));
    $wert = str_replace("\0", '', $wert);
    return mb_substr($wert, 0, $max);
}

function einzeilig(string $s): string
{
    return trim(preg_replace('/[\r\n\t]+/', ' ', $s) ?? '');
}

/**
 * Minimaler SMTP-Versand (AUTH LOGIN). $cfg: host, port, secure ('ssl' | 'tls' | ''), user, pass.
 * Gibt bei Fehlern false zurück und schreibt nur den SMTP-Status (ohne Inhalte) ins Fehlerprotokoll.
 */
function smtp_senden(array $cfg, string $an, string $betreff, string $text, array $kopf): bool
{
    $host = ($cfg['secure'] ?? 'ssl') === 'ssl' ? 'ssl://' . $cfg['host'] : $cfg['host'];
    $fp = @stream_socket_client($host . ':' . (int)$cfg['port'], $errno, $errstr, 15);
    if (!$fp) { error_log("Kontaktformular SMTP: Verbindung fehlgeschlagen ($errno $errstr)"); return false; }
    stream_set_timeout($fp, 15);
    $lesen = function () use ($fp): string {
        $antwort = '';
        while (($zeile = fgets($fp, 515)) !== false) { $antwort .= $zeile; if (isset($zeile[3]) && $zeile[3] === ' ') break; }
        return $antwort;
    };
    $befehl = function (string $cmd, array $erwartet) use ($fp, $lesen): bool {
        if ($cmd !== '') fwrite($fp, $cmd . "\r\n");
        $antwort = $lesen();
        if (!in_array((int)substr($antwort, 0, 3), $erwartet, true)) {
            error_log('Kontaktformular SMTP: unerwartete Antwort ' . trim(substr($antwort, 0, 120)));
            return false;
        }
        return true;
    };
    $absender = $cfg['user'];
    $ok = $befehl('', [220]) && $befehl('EHLO www.schleus.com', [250]);
    if ($ok && ($cfg['secure'] ?? '') === 'tls') {
        $ok = $befehl('STARTTLS', [220])
            && stream_socket_enable_crypto($fp, true, STREAM_CRYPTO_METHOD_TLS_CLIENT)
            && $befehl('EHLO www.schleus.com', [250]);
    }
    $ok = $ok && $befehl('AUTH LOGIN', [334]) && $befehl(base64_encode($cfg['user']), [334])
        && $befehl(base64_encode($cfg['pass']), [235])
        && $befehl('MAIL FROM:<' . $absender . '>', [250]) && $befehl('RCPT TO:<' . $an . '>', [250, 251])
        && $befehl('DATA', [354]);
    if ($ok) {
        $kopf = ['Date' => date('r'), 'Message-ID' => '<' . bin2hex(random_bytes(12)) . '@schleus.com>',
                 'To' => '<' . $an . '>', 'Subject' => $betreff] + $kopf;
        $daten = '';
        foreach ($kopf as $k => $v) $daten .= "$k: $v\r\n";
        $rumpf = preg_replace("/\r?\n/", "\r\n", $text);
        $rumpf = preg_replace('/^\./m', '..', $rumpf);           // Dot-Stuffing
        $ok = $befehl($daten . "\r\n" . $rumpf . "\r\n.", [250]);
    }
    fwrite($fp, "QUIT\r\n");
    fclose($fp);
    return $ok;
}

if (($_SERVER['REQUEST_METHOD'] ?? '') !== 'POST') {
    header('Location: kontakt.html', true, 303);
    exit;
}

// Während der Wartung keine Nachrichten annehmen
if (is_file(__DIR__ . '/WARTUNG')) {
    antwort(false, 'Das Formular ist während der Wartung nicht verfügbar. Bitte schreiben Sie direkt an ' . EMPFAENGER . '.', 503, $json);
}

// Spam-Schutz 1: verstecktes Feld muss leer bleiben (stillschweigend „erfolgreich“)
if (feld('website', 200) !== '') {
    antwort(true, 'Vielen Dank für Ihre Nachricht.', 200, $json);
}

// Spam-Schutz 2: zu schnelles Absenden (Zeitstempel setzt das Skript der Seite)
$t = (int)feld('t', 20);
if ($t > 0 && (time() * 1000 - $t) < 3000) {
    antwort(true, 'Vielen Dank für Ihre Nachricht.', 200, $json);
}

$name      = einzeilig(feld('name', 120));
$org       = einzeilig(feld('organisation', 160));
$email     = einzeilig(feld('email', 200));
$anliegen  = einzeilig(feld('anliegen', 60));
$nachricht = feld('nachricht', 8000);
$einwilligung = feld('einwilligung', 10) !== '';

if ($name === '' || $nachricht === '' || !$einwilligung || !filter_var($email, FILTER_VALIDATE_EMAIL)) {
    antwort(false, 'Bitte füllen Sie alle Pflichtfelder aus, geben Sie eine gültige E-Mail-Adresse an und bestätigen Sie die Einwilligung.', 422, $json);
}
if (!in_array($anliegen, ANLIEGEN, true)) {
    $anliegen = 'Allgemeine Anfrage';
}

// Zusatzangaben je nach Anliegen (alle optional): Feldname => Bezeichnung in der E-Mail
const KONTEXT = [
    'Vortrag / Keynote'  => ['Veranstaltung', ['termin' => 'Termin', 'ort' => 'Ort / Format', 'veranstaltung' => 'Art', 'teilnehmende' => 'Teilnehmende']],
    'Research-Sparring'  => ['Vorhaben', ['sp_thema' => 'Worum geht es', 'sp_stand' => 'Stand', 'sp_zeit' => 'Zeitrahmen']],
    'Presse / Interview' => ['Medienanfrage', ['pr_medium' => 'Medium', 'pr_format' => 'Format', 'pr_frist' => 'Redaktionsschluss']],
];
$kontext = '';
$frist = '';
if (isset(KONTEXT[$anliegen])) {
    [$titel, $felder] = KONTEXT[$anliegen];
    foreach ($felder as $feldname => $bez) {
        $wert = einzeilig(feld($feldname, 160));
        if ($wert === '') continue;
        $kontext .= str_pad($bez . ':', 19) . $wert . "\n";
        if ($feldname === 'pr_frist') $frist = mb_substr($wert, 0, 40);
    }
    if ($kontext !== '') $kontext = $titel . "\n" . $kontext . "\n";
}

$betreff = 'Anfrage über die Website: ' . $anliegen . ($frist !== '' ? ' – Frist: ' . $frist : '');
$text = "Neue Anfrage über das Kontaktformular auf www.schleus.com\n\n"
      . "Anliegen:     {$anliegen}\n"
      . "Name:         {$name}\n"
      . ($org !== '' ? "Organisation: {$org}\n" : '')
      . "E-Mail:       {$email}\n"
      . "Eingang:      " . date('d.m.Y, H:i') . " Uhr\n\n"
      . $kontext
      . "Nachricht:\n" . str_replace("\r\n", "\n", $nachricht) . "\n\n"
      . "—\nDie Einwilligung zur Verarbeitung der Angaben wurde im Formular bestätigt.\n"
      . "Antworten Sie direkt auf diese E-Mail, um {$name} zu erreichen.\n";

$kopf = [
    'From'         => '=?UTF-8?B?' . base64_encode(ABSENDER_NAME) . '?= <' . ABSENDER . '>',
    'Reply-To'     => '=?UTF-8?B?' . base64_encode($name) . '?= <' . $email . '>',
    'MIME-Version' => '1.0',
    'Content-Type' => 'text/plain; charset=UTF-8',
    'Content-Transfer-Encoding' => '8bit',
    'X-Mailer'     => 'schleus.com Kontaktformular',
];

$betreffKodiert = '=?UTF-8?B?' . base64_encode($betreff) . '?=';

// Versand über SMTP mit Anmeldung am Postfach formular@schleus.com (zuverlässig, DKIM-signiert).
// Die Zugangsdaten stehen NICHT im Repository, sondern in einer Datei eine Ebene oberhalb
// des Webordners (z. B. domains/schleus.com/kontakt-smtp.php), die nur auf dem Server liegt.
$smtp = null;
$befund = 'Datei nicht gefunden';
$orte = array_unique([__DIR__, dirname(__DIR__), dirname(__DIR__, 2), dirname(__DIR__, 3),
                      dirname($_SERVER['DOCUMENT_ROOT'] ?? __DIR__)]);
foreach ($orte as $ort) {
    $smtpDatei = $ort . '/kontakt-smtp.php';
    if (!@is_file($smtpDatei)) continue;
    if (!is_readable($smtpDatei)) { $befund = 'Datei nicht lesbar'; continue; }
    $cfg = require $smtpDatei;
    if (is_array($cfg) && !empty($cfg['user']) && !empty($cfg['pass'])) { $smtp = $cfg; break; }
    $befund = 'Datei unvollstaendig';
}
// Kennzeichnung des Versandwegs (ohne Inhalte), damit sich die Einrichtung von außen prüfen lässt
header('X-Kontakt-Versand: ' . ($smtp ? 'smtp' : 'php-mail (' . $befund . ')'));
if ($smtp) {
    $ok = smtp_senden($smtp, EMPFAENGER, $betreffKodiert, $text, $kopf);
} else {
    $ok = mail(EMPFAENGER, $betreffKodiert, $text, $kopf, '-f' . ABSENDER);
}

if (!$ok) {
    antwort(false, 'Ihre Nachricht konnte leider nicht gesendet werden. Bitte schreiben Sie direkt an ' . EMPFAENGER . '.', 500, $json);
}
antwort(true, 'Vielen Dank für Ihre Nachricht. Ich melde mich innerhalb von zwei Werktagen persönlich bei Ihnen.', 200, $json);
