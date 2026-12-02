/*
 * Banner cookie + Google Tag Manager – STED di AC
 * (adattato da public/assets/consent.js del repo bobbocci/mtc-roma)
 *
 * - All'apertura: Consent Mode v2 tutto "denied". GTM NON viene caricato: nessuna richiesta a Google prima del consenso.
 * - GTM si carica solo se i "statistici" sono accettati (scelta salvata o appena fatta).
 * - Alla scelta: gtag('consent','update', …) + evento dataLayer 'consent_update'. Se si revoca, si cancellano i cookie _ga.
 * - Oggi c'è una sola categoria facoltativa: "statistici" (GA4 → analytics_storage).
 *   Quando si attivano Google Ads o remarketing: aggiungere la categoria marketing (ad_storage),
 *   aumentare VERSION (il banner viene riproposto a tutti) e aggiornare la pagina privacy.
 * - Rifiuta, la X ed Esc = solo strumenti tecnici. Scelta valida 6 mesi; si riapre da "Preferenze cookie" nel footer.
 * - Configurazione da base.html: window.STED_CONSENT = { gtm: 'GTM-…' | '', policy: 'url privacy' }.
 */
(function () {
  'use strict';

  var CFG = window.STED_CONSENT || {};
  var KEY = 'sted_consent';
  var VERSION = 1;
  var DAYS = 182;

  var state = null; // { v, ts, stat }
  var gtmLoaded = false;

  window.dataLayer = window.dataLayer || [];
  function gtag() { window.dataLayer.push(arguments); }
  window.gtag = window.gtag || gtag;

  gtag('consent', 'default', {
    analytics_storage: 'denied', ad_storage: 'denied',
    ad_user_data: 'denied', ad_personalization: 'denied',
    functionality_storage: 'granted', security_storage: 'granted',
    wait_for_update: 500
  });

  function read() {
    try {
      var s = JSON.parse(localStorage.getItem(KEY) || 'null');
      if (!s || s.v !== VERSION) return null;
      if (Date.now() - s.ts > DAYS * 864e5) return null;
      return s;
    } catch (e) { return null; }
  }
  function save(stat) {
    state = { v: VERSION, ts: Date.now(), stat: !!stat };
    try { localStorage.setItem(KEY, JSON.stringify(state)); } catch (e) { /* navigazione privata */ }
    apply();
  }
  function apply() {
    if (!state) return;
    gtag('consent', 'update', { analytics_storage: state.stat ? 'granted' : 'denied' });
    window.dataLayer.push({ event: 'consent_update', consent_statistici: state.stat });
    if (state.stat) loadGTM(); else clearGA();
  }

  // Revoca: tolgo i cookie di Google Analytics già presenti (_ga, _ga_XXXX), sul sito e sul dominio principale
  function clearGA() {
    var host = location.hostname, parts = host.split('.'), domains = [host, '.' + host];
    if (parts.length > 2) domains.push('.' + parts.slice(-2).join('.'));
    document.cookie.split(';').forEach(function (c) {
      var n = c.split('=')[0].trim();
      if (n === '_ga' || n.indexOf('_ga_') === 0 || n === '_gid') {
        domains.forEach(function (d) {
          document.cookie = n + '=; expires=Thu, 01 Jan 1970 00:00:00 GMT; path=/; domain=' + d;
        });
        document.cookie = n + '=; expires=Thu, 01 Jan 1970 00:00:00 GMT; path=/';
      }
    });
  }

  function loadGTM() {
    if (!CFG.gtm || gtmLoaded) return;
    gtmLoaded = true;
    window.dataLayer.push({ 'gtm.start': new Date().getTime(), event: 'gtm.js' });
    var s = document.createElement('script');
    s.async = true;
    s.src = 'https://www.googletagmanager.com/gtm.js?id=' + encodeURIComponent(CFG.gtm);
    document.head.appendChild(s);
  }

  var box;
  function build() {
    box = document.createElement('div');
    box.className = 'cc';
    box.setAttribute('role', 'dialog');
    box.setAttribute('aria-labelledby', 'cc-title');
    box.setAttribute('aria-describedby', 'cc-text');
    box.innerHTML =
      '<button type="button" class="cc-x" data-cc="reject" aria-label="Chiudi senza accettare">×</button>' +
      '<p class="cc-title" id="cc-title"><span class="flag" aria-hidden="true"></span>Cookie e privacy</p>' +
      '<p id="cc-text">Usiamo cookie tecnici, necessari al sito. Solo con il tuo consenso usiamo anche strumenti ' +
      '<b>statistici</b> (Google Analytics), per capire in forma aggregata come viene usato il sito. ' +
      'Puoi cambiare idea in ogni momento da “Preferenze cookie” in fondo alla pagina. ' +
      '<a href="' + (CFG.policy || '#') + '">Privacy e cookie</a></p>' +
      '<div class="cc-prefs" hidden>' +
        '<label><input type="checkbox" checked disabled> <span><b>Tecnici</b> · sempre attivi</span></label>' +
        '<label><input type="checkbox" data-cc-opt="stat"> <span><b>Statistici</b> · Google Analytics</span></label>' +
      '</div>' +
      '<div class="cc-actions">' +
        '<button type="button" class="cc-btn" data-cc="reject">Rifiuta</button>' +
        '<button type="button" class="cc-btn" data-cc="accept">Accetta</button>' +
        '<button type="button" class="cc-link" data-cc="custom">Personalizza</button>' +
        '<button type="button" class="cc-btn" data-cc="save" hidden>Salva le scelte</button>' +
      '</div>';
    document.body.appendChild(box);
    box.addEventListener('click', function (e) {
      var b = e.target.closest('[data-cc]');
      if (!b) return;
      var a = b.getAttribute('data-cc');
      if (a === 'accept') { save(true); close(); }
      else if (a === 'reject') { save(false); close(); }
      else if (a === 'custom') { prefs(true); box.querySelector('[data-cc-opt=stat]').focus(); }
      else if (a === 'save') { save(box.querySelector('[data-cc-opt=stat]').checked); close(); }
    });
    box.addEventListener('keydown', function (e) { if (e.key === 'Escape') { save(false); close(); } });
  }
  function prefs(show) {
    box.querySelector('.cc-prefs').hidden = !show;
    box.querySelector('[data-cc=custom]').hidden = show;
    box.querySelector('[data-cc=save]').hidden = !show;
  }
  function open(withPrefs, focus) {
    if (!box) build();
    box.querySelector('[data-cc-opt=stat]').checked = !!(state && state.stat);
    prefs(!!withPrefs);
    box.hidden = false;
    document.body.classList.add('cc-open');
    if (focus) box.querySelector(withPrefs ? '[data-cc-opt=stat]' : '[data-cc=reject]').focus({ preventScroll: true });
  }
  function close() {
    box.hidden = true;
    document.body.classList.remove('cc-open');
  }

  // Subito (nell'head): se c'è un consenso salvato lo applico (GTM parte solo se i statistici sono accettati)
  state = read();
  if (state) apply();

  function init() {
    if (!state) open(false, false);
    document.addEventListener('click', function (e) {
      var l = e.target.closest && e.target.closest('[data-cc-open]');
      if (l) { e.preventDefault(); open(true, true); }
    });
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init); else init();
})();
