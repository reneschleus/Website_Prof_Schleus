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
    'Vortrag / Keynote', 'Research-Sparring', 'Studienprojekt (SMF)', 'Forschung / Kooperation',
    'Lehre / Hochschule', 'Presse / Interview', 'Sonstiges',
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
    $anliegen = 'Sonstiges';
}

$betreff = 'Anfrage über die Website: ' . $anliegen;
$text = "Neue Anfrage über das Kontaktformular auf www.schleus.com\n\n"
      . "Anliegen:     {$anliegen}\n"
      . "Name:         {$name}\n"
      . ($org !== '' ? "Organisation: {$org}\n" : '')
      . "E-Mail:       {$email}\n"
      . "Eingang:      " . date('d.m.Y, H:i') . " Uhr\n\n"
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

$ok = mail(EMPFAENGER, '=?UTF-8?B?' . base64_encode($betreff) . '?=', $text, $kopf, '-f' . ABSENDER);

if (!$ok) {
    antwort(false, 'Ihre Nachricht konnte leider nicht gesendet werden. Bitte schreiben Sie direkt an ' . EMPFAENGER . '.', 500, $json);
}
antwort(true, 'Vielen Dank für Ihre Nachricht. Ich melde mich zeitnah persönlich bei Ihnen.', 200, $json);
