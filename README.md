# Sito STED di AC (stedportodiroma.it)

Sito statico generato con Python + Jinja2. Nessun database: su Aruba vanno solo HTML, CSS e lo script PHP del form.

## Struttura

| Cartella / file | Cosa contiene |
| --- | --- |
| `site.json` | Dati dello studio: nome, codice STED, indirizzo, telefoni, menu. Si cambiano qui e valgono per tutto il sito. |
| `templates/base.html` | Intestazione, menu, footer, dati strutturati. |
| `templates/pages/` | Una pagina per file. Il percorso del file è l'URL: `pratiche-nautiche/bandiera-estera.html` → `/pratiche-nautiche/bandiera-estera/`. |
| `static/css/site.css` | Stile. |
| `public/` | File copiati così come sono nella radice del sito: `invia.php`, `.htaccess`, libreria PHPMailer. |
| `.github/workflows/deploy.yml` | Deploy automatico su Aruba a ogni push su `main`. |

Le parti tra `<span class="todo">` sono segnaposto da completare con Ambra: nell'anteprima appaiono evidenziate in giallo.

## Prima del lancio: `online`

In `site.json` il campo `"online": false` mette `noindex` su tutte le pagine e blocca i motori di ricerca in `robots.txt`. Va lasciato così finché il sito è in revisione. Al lancio mettilo a `true`: le pagine tornano indicizzabili e la sitemap si popola.

## Generare il sito in locale

```bash
pip install -r requirements.txt
python build.py            # sito di produzione in dist/
python build.py --preview  # anteprima in preview/ (link a index.html, form disattivato)
```

Per vedere `dist/` nel browser: `python -m http.server -d dist 8000` e apri http://localhost:8000.

## Deploy automatico (GitHub → Aruba)

1. Crea un repository **privato** su GitHub e carica questa cartella.
2. In *Settings → Secrets and variables → Actions*:
   - Secrets: `FTP_USERNAME` (es. `20450464@aruba.it`) e `FTP_PASSWORD`.
   - Variables: `FTP_SERVER_DIR` = cartella del sito sul server, con `/` finale. Verificala in FileZilla: è la cartella dove deve stare `index.html`.
3. Per ora il deploy si lancia a mano: *Actions → Deploy su Aruba → Run workflow*. Quando il sito è approvato, attiva il deploy automatico togliendo il commento alle righe `push:` nel workflow: da lì ogni push su `main` genera il sito e carica via FTPS su `ftplnx02.aruba.it` solo i file cambiati.

**Primo deploy:** fallo su un webspace vuoto o, per prova, con `FTP_SERVER_DIR` su una sottocartella di test. L'azione scrive sul server il file `.ftp-deploy-sync-state.json` e da lì in poi cancella i file che rimuovi dal progetto (mai quelli che non ha caricato lei).

Se un giorno Aruba sposta l'hosting su un altro server, il deploy fallisce con un errore di certificato: aggiorna `server:` nel workflow con il nuovo nome (lo vedi nel certificato in FileZilla).

## Form preventivo

1. Copia `public/config.example.php` come `config.php`, inserisci la password della casella email.
2. Caricalo **a mano** con FileZilla nella radice del sito, accanto a `invia.php`. È escluso da Git e dal deploy.
3. Prova il form dal sito online: arriva una mail con la richiesta, la risposta va direttamente al cliente (Reply-To).

`.htaccess` blocca l'accesso via web a `config.php` e alla cartella `lib/`.
