# Sito STED di AC – stedportodiroma.it

Sito di STED di AC, ditta individuale di **Ambra Crocenzi**, Sportello Telematico del Diportista autorizzato MIT
cod. AGRM197801, P.IVA 15786821007. Sede: Lungomare Duca degli Abruzzi 84, int. 833, 00121 Roma (Porto Turistico di Roma).
Specializzato in pratiche nautiche, clienti in tutta Italia; in più apertura partita IVA, consulenza startup, successioni (blocco "Altri servizi" in home). Il proprietario del repo (Roberto) è consulente marketing/UX:
rispondi in italiano, fai tu le modifiche e il push, spiega in modo semplice cosa cambia.

## Come funziona

- Generatore statico: `python build.py` → `dist/`; `python build.py --preview` → `preview/` (link a index.html, form spento, niente GTM).
- Dati dello studio in `site.json`; pagine in `templates/pages/` (il percorso del file è l'URL); stile in `static/css/site.css`.
- `public/` va copiato nella radice: `invia.php` (form via PHPMailer + SMTP Aruba), `.htaccess`, `lib/PHPMailer/`.
  `config.php` con la password SMTP NON è nel repo: si carica a mano via FTP.
- Deploy: GitHub Actions `Deploy su Aruba`, FTPS su `ftplnx02.aruba.it`. Per ora SOLO manuale (Run workflow);
  `FTP_SERVER_DIR` = `/www.stedportodiroma.it/` (sito in produzione, dal 02/12/2026). Nessun ambiente di prova: ogni deploy va online.
  Roberto è d'accordo che Claude lanci il deploy dopo ogni modifica che lui chiede (`gh workflow run "Deploy su Aruba"`); push automatico non attivo.
- `"online": false` in `site.json` = noindex su tutto e robots.txt che blocca. Messo `true` il 02/12/2026 (sito online).
- Testi da confermare: `<span class="todo">` (evidenziati in giallo): vanno eliminati prima di ogni pubblicazione.

## Regole di contenuto

- Niente prezzi né tempi di disbrigo: sempre "preventivo su misura".
  Unica eccezione voluta da Ambra (01/12): "Procedura express per la bandiera polacca: pratica in 24 ore" (bandiera-estera).
  È un servizio a pagamento in più, su richiesta: il costo NON va pubblicato.
- MAI dire che la titolare è avvocato (problemi con l'Ordine). Formula approvata da Ambra: "in sede c'è un avvocato
  specializzato in diritto della navigazione e tributario", senza nome, senza Ordine, senza collegarlo alla titolare.
  Niente "solo nautica" (ci sono gli altri servizi). "Specializzato" resta solo per l'avvocato: per lo studio
  Ambra non vuole la ripetizione (es. "la nautica è il nostro lavoro di ogni giorno").
- Bandiera estera (Polonia la più richiesta): tono informativo, mai come scorciatoia per aggirare regole italiane.
- Professionisti: noleggio/locazione (conversione a uso commerciale, anche privati che fanno charter),
  cantieri (perfezionamento attivo, pratiche doganali), broker (passaggi di proprietà).

## Tracciamento

- GTM `GTM-M7G25M5W` (account GTM "STED di AC"), caricato da `static/js/consent.js` (banner cookie proprio, da Shaolin):
  Consent Mode v2 tutto negato; GTM si carica SOLO dopo aver accettato i "statistici" (dal 03/12/2026: prima del consenso nessuna richiesta a Google;
  alla revoca si cancellano i cookie _ga). Una sola categoria facoltativa "statistici" (analytics_storage), scelta in localStorage
  `sted_consent` per 6 mesi, "Preferenze cookie" nel footer. Se arrivano Ads/remarketing: categoria marketing, VERSION+1, privacy.
- GA4: stream `www.stedportodiroma.it`, ID misurazione `G-L9CSFTD8JX` (configurato in GTM, non nel codice).
- Eventi dataLayer: `click_to_call` (numero, posizione), `click_whatsapp` (posizione), `consent_update`,
  `generate_lead` (pagina /grazie/, parametri `metodo`, `pratica` = chiave del form). invia.php rimanda a
  /grazie/?pratica=…&lead=<codice>: senza `lead` l'evento non parte, e ogni codice conta una volta (sessionStorage).
- In GTM (pubblicato il 30/11/2026): Google Tag GA4 su All Pages + 3 tag evento GA4 (attivatori CE - <evento>,
  variabili DLV - posizione/numero/metodo). Tutti richiedono `analytics_storage` (modalità basic); Ads/remarketing
  dovranno richiedere `ad_storage`. Verificato in anteprima: eventi presenti, tag bloccati dal consenso (manca il banner).

## Da fare prima del lancio

- GA4 (proprietà "STED di AC", ID 566248317, account 417700957): eventi chiave click_to_call, click_whatsapp, generate_lead già con la stella
  (verificato il 02/12/2026). Fatto il 30/11: GTM versione 3 con DLV - pratica; dimensione personalizzata Pratica,
  conservazione 14 mesi, Google Signals spento. Attenzione: nello stesso login GA4 ci sono altri clienti (es. "Fabio GA4"): controllare sempre il nome.
- Informativa privacy e cookie approvata da Ambra il 02/12/2026 (titolare Ambra, contatto ambra@stedportodiroma.it, PEC).
  Se cambiano strumenti (Ads, remarketing) va aggiornata. Font ospitati sul sito dal 03/12/2026 (static/fonts, niente Google Fonts).
- Testi: nessun contenuto in giallo rimasto (02/12/2026, Ambra ha validato tutto).
- Form: `to_email` in `config.php` può essere un elenco: ambra@stedportodiroma.it + bob.bocci@gmail.com (copia per Roberto, SOLO per i test:
  va tolta da `config.php` dopo il lancio, altrimenti Roberto riceve dati dei clienti non previsti dall'informativa).
  Il `config.php` sul server va aggiornato a mano via FTP (nel repo cambia solo `config.example.php`).
  Il form invia con la casella dedicata info@stedportodiroma.it (smtp_user = from_email), provato il 02/12/2026.
  Sito caricato sulla radice `/www.stedportodiroma.it/` (`FTP_SERVER_DIR`).
- LANCIO fatto il 02/12/2026: sito sulla radice, `online: true`, sitemap inviata in Search Console. Cartella `test` non più sul server (verificato 08/12/2026: /test/ risponde 404).
  Resta: togliere bob.bocci@gmail.com da `to_email`. Deploy automatico NON attivo (si lancia a mano su richiesta).
  Se la home mostra una versione vecchia dopo un deploy: svuotare HiSpeed Cache dal pannello Aruba (gestione cache del sito).
- Search Console: proprietà Dominio `stedportodiroma.it` verificata il 30/11/2026 (account bob.bocci@gmail.com, record TXT
  google-site-verification su DNS Aruba: non rimuoverlo). Sitemap `https://www.stedportodiroma.it/sitemap.xml` inviata il 02/12/2026.
- Google Business Profile LIVE dal 02/12/2026 (categoria "Agenzia pratiche auto e barche"); link breve già in `site.json` → `sameAs`.
  Lo sportello ha aperto da pochi mesi: niente anni di attività né storia. Appena ci sono recensioni su GBP, embedderle in Chi siamo.

## SEO tecnica

- I dati strutturati li genera `build.py` (`structured_data`): ProfessionalService con @id, geo, orari, P.IVA, titolare;
  BreadcrumbList su tutte le pagine interne; Service per le pagine in `site.json` → `servizi`; FAQPage ricavata dai
  `<details>` della pagina (le risposte con `todo` sono escluse). Nomi delle briciole in `site.json` → `nomi`.
- Favicon, apple-touch-icon e og-image (1200×630) in `static/img/`.
