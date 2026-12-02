<?php
// Copia questo file come config.php, compila i valori e caricalo sul server a mano.
// config.php è escluso da Git e dal deploy automatico: non finisce mai su GitHub.
return [
    'smtp_host'   => 'smtps.aruba.it',
    'smtp_port'   => 465,
    'smtp_secure' => 'ssl',
    'smtp_user'   => 'info@stedportodiroma.it',
    'smtp_pass'   => 'PASSWORD-DELLA-CASELLA',
    'from_email'  => 'info@stedportodiroma.it',
    // Destinatari delle richieste: uno o più indirizzi.
    'to_email'    => ['ambra@stedportodiroma.it', 'bob.bocci@gmail.com'],
];
