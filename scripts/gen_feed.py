#!/usr/bin/env python3
"""AKAN — feed de productos (Google Merchant Center, RSS 2.0 + g:) SOLO con
productos públicos (CR-08).

Regla: un medicamento (con receta o de libre venta) jamás sale de la casa en
un feed, anuncio o catálogo. Entra al feed únicamente lo que la API marca
``visibility == "publico"`` (contrato v1.8) o, mientras la API no mande
``visibility``, lo que NO es ``is_rx`` y NO está en RESTRICTED_CODES.

Uso:
  python3 scripts/gen_feed.py --out feed.xml                 # API de producción
  python3 scripts/gen_feed.py --api http://localhost:8070 --out feed.xml
  python3 scripts/gen_feed.py --fixture scripts/fixtures/products_sample.json --check
``--check`` no escribe: genera el feed en memoria y FALLA (exit 1) si algún
código restringido o alguna molécula aparece en él. Úsalo en CI.
"""
import argparse
import json
import re
import sys
import urllib.request
from xml.sax.saxutils import escape

API_DEFAULT = "https://odoo-production-3a20.up.railway.app"
SITE = "https://soyakan.com"
BRAND = "AKAN"

RESTRICTED_CODES = {
    "AKAN-ESENCIAL", "AKAN-COMPLETO", "AKAN-KIT", "AKAN-DUTA",
    "AKAN-SILD", "AKAN-TADA", "AKAN-KITCONF",
    "AKAN-MINOX", "AKAN-SHAMPOO",
}
MOLECULAS = re.compile(
    r"finasterid|minoxidil|sildenafil|tadalafil|dutasterid|ketoconazol",
    re.IGNORECASE)
LEYENDA = "Suplemento alimenticio. Este producto no es un medicamento."


def is_public(p):
    code = str(p.get("code") or "").strip().upper()
    if not code or code.startswith("ITZA-"):
        return False  # feed AKAN: la marca hermana tiene su propio sitio
    if code in RESTRICTED_CODES:
        return False
    if p.get("purchasable") is False:
        return False
    vis = p.get("visibility")
    if vis is not None:
        return vis == "publico"
    return p.get("is_rx") is not True


def fetch(api):
    with urllib.request.urlopen(api.rstrip("/") + "/akan/api/products",
                                timeout=20) as r:
        return json.load(r)


def build(products):
    items = []
    for p in products:
        if not is_public(p):
            continue
        code = p["code"].strip().upper()
        desc = (p.get("description") or "").strip()
        if "no es un medicamento" not in desc.lower():
            desc = (desc + " " + LEYENDA).strip()
        items.append(
            "    <item>\n"
            f"      <g:id>{escape(code)}</g:id>\n"
            f"      <g:title>{escape(p.get('name') or code)}</g:title>\n"
            f"      <g:description>{escape(desc)}</g:description>\n"
            f"      <g:link>{SITE}/tienda.html#{escape(code.lower())}</g:link>\n"
            f"      <g:image_link>{escape(p.get('image_url') or '')}</g:image_link>\n"
            f"      <g:availability>{'in_stock' if p.get('in_stock', True) else 'out_of_stock'}</g:availability>\n"
            f"      <g:price>{float(p.get('price') or 0):.2f} MXN</g:price>\n"
            f"      <g:brand>{BRAND}</g:brand>\n"
            "      <g:condition>new</g:condition>\n"
            "      <g:adult>no</g:adult>\n"
            "    </item>")
    return (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<rss version="2.0" xmlns:g="http://base.google.com/ns/1.0">\n'
        "  <channel>\n"
        f"    <title>{BRAND} — cuidado diario sin receta</title>\n"
        f"    <link>{SITE}/tienda.html</link>\n"
        "    <description>Solo productos de libre venta no medicamentosos (CR-08).</description>\n"
        + "\n".join(items) + ("\n" if items else "")
        + "  </channel>\n</rss>\n")


def check(xml):
    errors = []
    for code in RESTRICTED_CODES:
        if code in xml.upper():
            errors.append(f"código restringido en el feed: {code}")
    m = MOLECULAS.search(xml)
    if m:
        errors.append(f"molécula en el feed: «{m.group(0)}»")
    return errors


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--api", default=API_DEFAULT)
    ap.add_argument("--fixture", help="JSON local en vez de la API")
    ap.add_argument("--out", help="archivo de salida (omitir con --check)")
    ap.add_argument("--check", action="store_true")
    a = ap.parse_args()
    if a.fixture:
        with open(a.fixture, encoding="utf-8") as f:
            data = json.load(f)
    else:
        data = fetch(a.api)
    products = data.get("products") if isinstance(data, dict) else data
    xml = build(products or [])
    errors = check(xml)
    n = xml.count("<item>")
    if errors:
        for e in errors:
            print("FAIL:", e, file=sys.stderr)
        sys.exit(1)
    if a.check:
        print(f"OK feed: {n} ítem(s) públicos, sin códigos restringidos ni moléculas")
        return
    if a.out:
        with open(a.out, "w", encoding="utf-8") as f:
            f.write(xml)
        print(f"feed escrito: {a.out} ({n} ítems)")
    else:
        sys.stdout.write(xml)


if __name__ == "__main__":
    main()
