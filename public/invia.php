<?php
// Invio del form preventivo via SMTP (PHPMailer).
// Le credenziali stanno in config.php, che NON va nel repository: copialo da config.example.php
// e caricalo a mano sul server una volta sola.

declare(strict_types=1);

use PHPMailer\PHPMailer\PHPMailer;
use PHPMailer\PHPMailer\Exception;

require __DIR__ . '/lib/PHPMailer/Exception.php';
require __DIR__ . '/lib/PHPMailer/PHPMailer.php';
require __DIR__ . '/lib/PHPMailer/SMTP.php';

if (!is_file(__DIR__ . '/config.php')) {
    http_response_code(500);
    exit('Configurazione mancante.');
}
$cfg = require __DIR__ . '/config.php';

// Cartella in cui sta il sito: '' in produzione, '/test' nella copia di prova
$base = rtrim(str_replace('\\', '/', dirname($_SERVER['SCRIPT_NAME'] ?? '/')), '/');

function vai(string $percorso): void
{
    global $base;
    header('Location: ' . $base . $percorso, true, 303);
    exit;
}

function torna(string $esito): void
{
    vai('/contatti/?esito=' . $esito . '#preventivo');
}

if ($_SERVER['REQUEST_METHOD'] !== 'POST') {
    torna('errore');
}

// Trappola antispam: il campo nascosto deve restare vuoto
if (!empty($_POST['sito_web'])) {
    vai('/grazie/');
}

$campo = static fn(string $k, int $max): string => mb_substr(trim((string)($_POST[$k] ?? '')), 0, $max);
$nome      = $campo('nome', 120);
$telefono  = $campo('telefono', 40);
$email     = $campo('email', 160);
$pratica   = $campo('pratica', 40);
$messaggio = $campo('messaggio', 5000);

if ($nome === '' || $telefono === '' || $messaggio === ''
    || !filter_var($email, FILTER_VALIDATE_EMAIL)) {
    torna('errore');
}

$pratiche = [
    'passaggio' => 'Passaggio di proprietà',
    'bandiera' => 'Bandiera estera',
    'immatricolazione' => 'Immatricolazione',
    'noleggio' => 'Noleggio e uso commerciale',
    'legale' => 'Consulenza legale',
    'natanti-estero' => 'Natante all\'estero',
    'patente' => 'Rinnovo patente nautica',
    'licenza' => 'Licenza, certificato di sicurezza, VHF',
    'professionisti' => 'Servizi per cantieri o broker',
    'altri-servizi' => 'Partita IVA, startup o successioni',
    'altro' => 'Altro',
];
$chiave = isset($pratiche[$pratica]) ? $pratica : 'altro';
$praticaLabel = $pratiche[$chiave];

$mail = new PHPMailer(true);
try {
    $mail->isSMTP();
    $mail->Host       = $cfg['smtp_host'];
    $mail->Port       = (int)$cfg['smtp_port'];
    $mail->SMTPAuth   = true;
    $mail->Username   = $cfg['smtp_user'];
    $mail->Password   = $cfg['smtp_pass'];
    $mail->SMTPSecure = $cfg['smtp_secure'];
    $mail->CharSet    = 'UTF-8';

    $mail->setFrom($cfg['from_email'], 'Sito STED di AC');
    foreach ((array)$cfg['to_email'] as $destinatario) {
        $mail->addAddress($destinatario);
    }
    $mail->addReplyTo($email, $nome);
    $mail->Subject = 'Richiesta preventivo: ' . $praticaLabel . ' - ' . $nome;
    $mail->Body =
        "Nuova richiesta dal sito\n\n" .
        "Nome: {$nome}\nTelefono: {$telefono}\nEmail: {$email}\nPratica: {$praticaLabel}\n\n" .
        "Messaggio:\n{$messaggio}\n\n" .
        "Data: " . date('d/m/Y H:i') . "\n";

    $mail->send();
    // Codice dell'invio e tipo di pratica per l'evento generate_lead (conteggio unico in /grazie/)
    vai('/grazie/?pratica=' . rawurlencode($chiave) . '&lead=' . bin2hex(random_bytes(6)));
} catch (Exception $e) {
    error_log('Form preventivo: ' . $mail->ErrorInfo);
    torna('errore');
}
