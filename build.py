#!/usr/bin/env python3
"""Genera il sito statico di STED di AC.

Uso:
    python build.py            # build di produzione in dist/ (URL puliti)
    python build.py --preview  # build di anteprima in preview/ (link a index.html,
                               # form disattivato: per il prototipo da far rivedere)

Ogni file in templates/pages/ diventa una pagina. Il percorso del file decide l'URL:
    templates/pages/index.html                              -> /
    templates/pages/pratiche-nautiche/bandiera-estera.html  -> /pratiche-nautiche/bandiera-estera/
"""
import html as html_lib
import json
import re
import posixpath
import shutil
import sys
from datetime import date
from pathlib import Path

from jinja2 import Environment, FileSystemLoader, StrictUndefined

ROOT = Path(__file__).parent
PREVIEW = "--preview" in sys.argv
OUT = ROOT / ("preview" if PREVIEW else "dist")
SITE = json.loads((ROOT / "site.json").read_text(encoding="utf-8"))
PAGES_DIR = ROOT / "templates" / "pages"


def page_path(tpl: Path) -> str:
    """Percorso pubblico della pagina, es. 'pratiche-nautiche/bandiera-estera/' ('' per la home)."""
    rel = tpl.relative_to(PAGES_DIR).with_suffix("").as_posix()
    if rel == "index":
        return ""
    if rel.endswith("/index"):
        rel = rel[: -len("/index")]
    return rel + "/"


def make_url(current: str):
    """Restituisce url(target): link relativo da 'current' a 'target', valido offline e online."""

    def url(target: str = "") -> str:
        anchor = ""
        if "#" in target:
            target, anchor = target.split("#", 1)
            anchor = "#" + anchor
        is_page = target == "" or target.endswith("/")
        base = current.rstrip("/") if current else ""
        rel = posixpath.relpath(target or ".", base or ".")
        if is_page:
            rel = "" if rel == "." else rel + "/"
            if PREVIEW:
                rel += "index.html"
            elif rel == "":
                rel = "./"
        return rel + anchor

    return url


def _text(fragment: str) -> str:
    """Testo pulito da un frammento HTML."""
    t = re.sub(r"<[^>]+>", " ", fragment)
    return html_lib.unescape(re.sub(r"\s+", " ", t)).strip()


def structured_data(path: str, page_html: str) -> str:
    """Dati strutturati schema.org della pagina: attività, briciole, servizio, FAQ."""
    base = SITE["dominio"]
    org_id = base + "/#attivita"
    biz = {
        "@type": "ProfessionalService",
        "@id": org_id,
        "name": SITE["nome"],
        "description": "Sportello Telematico del Diportista (STED) autorizzato dal Ministero delle Infrastrutture e dei Trasporti, specializzato in pratiche nautiche.",
        "url": base + "/",
        "logo": base + "/static/img/apple-touch-icon.png",
        "image": base + "/static/img/og-image.png",
        "telephone": SITE["fisso_tel"],
        "vatID": "IT" + SITE["piva"],
        "founder": {"@type": "Person", "name": SITE["titolare"]},
        "address": {
            "@type": "PostalAddress",
            "streetAddress": SITE["indirizzo"],
            "postalCode": SITE["cap"],
            "addressLocality": SITE["citta"],
            "addressRegion": "RM",
            "addressCountry": "IT",
        },
        "geo": {"@type": "GeoCoordinates", "latitude": SITE["geo"]["lat"], "longitude": SITE["geo"]["lng"]},
        "openingHoursSpecification": [
            {"@type": "OpeningHoursSpecification", "dayOfWeek": o["giorni"], "opens": o["apre"], "closes": o["chiude"]}
            for o in SITE["orari_schema"]
        ],
        "areaServed": {"@type": "Country", "name": "Italia"},
    }
    if SITE.get("sameAs"):
        biz["sameAs"] = SITE["sameAs"]
    graph = [biz]

    # Briciole: Home > sezioni intermedie > pagina
    if path:
        parts = path.strip("/").split("/")
        trail = [""] + ["/".join(parts[: i + 1]) + "/" for i in range(len(parts))]
        graph.append({
            "@type": "BreadcrumbList",
            "itemListElement": [
                {"@type": "ListItem", "position": n + 1, "name": SITE["nomi"].get(p, p), "item": base + "/" + p}
                for n, p in enumerate(trail)
            ],
        })

    servizio = SITE.get("servizi", {}).get(path)
    if servizio:
        graph.append({
            "@type": "Service",
            "name": servizio["nome"],
            "description": servizio["descrizione"],
            "provider": {"@id": org_id},
            "areaServed": {"@type": "Country", "name": "Italia"},
            "url": base + "/" + path,
        })

    # FAQ ricavate dalla pagina; si saltano quelle con risposta ancora da scrivere
    faqs = []
    for q, a in re.findall(r"<details><summary>(.*?)</summary><div class=\"answer\">(.*?)</div></details>", page_html, re.S):
        if 'class="todo"' in a:
            continue
        faqs.append({"@type": "Question", "name": _text(q), "acceptedAnswer": {"@type": "Answer", "text": _text(a)}})
    if faqs:
        graph.append({"@type": "FAQPage", "mainEntity": faqs})

    data = {"@context": "https://schema.org", "@graph": graph}
    return '<script type="application/ld+json">\n' + json.dumps(data, ensure_ascii=False, indent=1) + "\n</script>"


def main() -> None:
    if OUT.exists():
        shutil.rmtree(OUT)
    OUT.mkdir()

    env = Environment(
        loader=FileSystemLoader(ROOT / "templates"),
        undefined=StrictUndefined,
        trim_blocks=True,
        lstrip_blocks=True,
        autoescape=False,
    )

    # Versione dei file statici (hash del contenuto): cambia a ogni modifica, così il browser
    # non usa CSS/JS vecchi dalla cache (il server li fa tenere 1 mese)
    import hashlib
    def ver(rel: str) -> str:
        return hashlib.md5((ROOT / rel).read_bytes()).hexdigest()[:8]

    pages = []
    for tpl in sorted(PAGES_DIR.rglob("*.html")):
        path = page_path(tpl)
        name = tpl.relative_to(ROOT / "templates").as_posix()
        html = env.get_template(name).render(
            site=SITE,
            path=path,
            url=make_url(path),
            canonical=SITE["dominio"] + "/" + path,
            preview=PREVIEW,
            inline_css=(ROOT / "static/css/site.css").read_text(encoding="utf-8") if PREVIEW else "",
            anno=date.today().year,
            ver=ver,
        )
        html = html.replace("<!--SCHEMA-->", structured_data(path, html), 1)
        dest = OUT / path / "index.html"
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_text(html, encoding="utf-8")
        noindex = path in {"grazie/", "404/", "privacy/"}  # mai in sitemap
        pages.append((path, noindex))

    # File statici (CSS, immagini) e, solo in produzione, i file PHP e di configurazione server
    shutil.copytree(ROOT / "static", OUT / "static")
    if not PREVIEW:
        shutil.copytree(ROOT / "public", OUT, dirs_exist_ok=True)
        today = date.today().isoformat()
        urls = "\n".join(
            f"  <url><loc>{SITE['dominio']}/{p}</loc><lastmod>{today}</lastmod></url>"
            for p, noindex in pages
            if not noindex
        )
        (OUT / "sitemap.xml").write_text(
            '<?xml version="1.0" encoding="UTF-8"?>\n'
            '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
            f"{urls}\n</urlset>\n",
            encoding="utf-8",
        )
        robots = (
            f"User-agent: *\nAllow: /\n\nSitemap: {SITE['dominio']}/sitemap.xml\n"
            if SITE.get("online")
            else "User-agent: *\nDisallow: /\n"
        )
        (OUT / "robots.txt").write_text(robots, encoding="utf-8")

    print(f"{len(pages)} pagine generate in {OUT.name}/")


if __name__ == "__main__":
    main()
