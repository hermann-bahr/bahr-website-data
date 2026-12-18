#!/usr/bin/env python3
"""Schreibt die .htaccess für bahr.univie.ac.at: Weiterleitungen auf bahr.acdh.oeaw.ac.at.

Liest mapping.csv und editions/, schreibt weiterleitung-univie/htaccess-302.txt (Probe)
und htaccess-301.txt (endgültig). Beide unterscheiden sich nur im Statuscode.

Aufruf:  python3 scripts/make_htaccess.py
"""
import csv
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "weiterleitung-univie"
NEW = "https://bahr.acdh.oeaw.ac.at/"
TV = "https://bahr-textverzeichnis.acdh.oeaw.ac.at/"
IA = "https://archive.org/download/hermann-bahr-texte/"

# Alte Seiten, zu denen es auf der neuen Website keine eigene Seite gibt
ERSATZ = {
    "einleitung": TV,  # Einleitung zum Textverzeichnis
    "textverzeichnis": TV,
    "zum-personenindex": NEW + "forschung__personenregister.html",
    "erklaerung-zur-barrierefreiheit": NEW + "imprint.html",
    "impressum-und-datenschutz": NEW + "imprint.html",
    "contact": NEW + "imprint.html",
    "zeitleiste": NEW + "leben.html",
    "ueber-die-zeitleiste": NEW + "leben.html",
    "seite-nicht-gefunden": NEW,
    "user/login": NEW,
}
ERSATZ_NODES = {"17877": NEW, "81341": NEW + "leben.html", "49398": NEW + "leben.html", "90886": TV}


def regeln(code):
    def rule(pattern, target, flags=""):
        return f"RewriteRule ^{P}{pattern}$ {target} [R={code},L,QSD,NC{flags}]"

    P = r"(?:bahr/)?(?:index\.php/)?"
    pages, nodes = dict(ERSATZ), dict(ERSATZ_NODES)
    with (ROOT / "mapping.csv").open(encoding="utf-8") as f:
        for row in csv.DictReader(f):
            alias = row["old_alias"].strip("/")
            if (ROOT / "editions" / row["file"]).exists():
                pages[alias] = NEW + row["file"].removesuffix(".xml") + ".html"
            if row["nid"]:
                nodes[row["nid"]] = pages[alias]  # KeyError: Ersatzziel in ERSATZ fehlt

    yield "# Weiterleitungen bahr.univie.ac.at -> bahr.acdh.oeaw.ac.at"
    yield "# Erzeugt mit scripts/make_htaccess.py (github.com/hermann-bahr/bahr-website-data)"
    yield f"# Statuscode: {code}"
    yield "RewriteEngine On"
    yield "RewriteBase /"
    yield ""
    yield "# Zertifikatserneuerung (ACME) nicht umleiten"
    yield r"RewriteRule ^\.well-known/ - [L]"
    yield ""
    yield "# Startseite"
    yield rule(r"(?:index\.php|bahr)?", NEW)
    yield ""
    yield "# PDFs und andere Dateien"
    yield rule(r"sites/all/ks/(.+)", NEW + "ks/$1")
    yield rule(r"sites/all/txt/(.+)", IA + "$1")
    yield rule(r"sites/all/(.+)", NEW + "files/sites-all/$1")
    yield rule(r"sites/default/files/styles/[^/]+/public/(.+?)(?:\.webp)?", NEW + "files/$1")
    yield rule(r"sites/default/files/(.+)", NEW + "files/$1")
    yield ""
    yield "# Seiten"
    for alias in sorted(pages):
        yield rule(re.escape(alias).replace(r"\-", "-") + "/?", pages[alias])
    yield ""
    yield "# Seiten über die Drupal-Nummer"
    for nid in sorted(nodes, key=int):
        yield rule(f"node/{nid}/?", nodes[nid])
    yield ""
    yield "# Ereignisse der Zeitleiste (alle übrigen Nummern)"
    yield rule(r"(?:node|ereignis)/([0-9]+)/?", NEW + "leben.html#node$1", ",NE")
    yield ""
    yield "# Alles andere: gleicher Pfad auf der neuen Website"
    yield rule("(.*)", NEW + "$1")


def main():
    OUT.mkdir(exist_ok=True)
    for code in (302, 301):
        lines = list(regeln(code))
        (OUT / f"htaccess-{code}.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")
        print(f"htaccess-{code}.txt: {sum(x.startswith('RewriteRule') for x in lines)} Regeln")


if __name__ == "__main__":
    main()
