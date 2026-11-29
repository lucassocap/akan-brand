#!/usr/bin/env python3
"""Auditoría «cero prueba social inventada» (LGS art. 306, PROFECO).

Falla (exit 1) si algún archivo PÚBLICO del sitio (HTML, JS, JSON-LD, meta,
llms.txt) trae contadores o cifras de prueba social que el negocio no puede
respaldar: «10,000+», «10 000», «+10», «miles de…», «N hombres/mujeres ya…»,
calificaciones o reseñas. Origen: 29-nov-2026, soyakan.com decía
«10,000+ hombres ya empezaron» y «+10,000 evaluaciones realizadas» con 0 ventas.

Uso: python3 scripts/audit_claims.py            (working tree)
     python3 scripts/audit_claims.py --url URL  (una página publicada, p. ej. el home en producción)
Si algún día hay una cifra real y documentada, se agrega a ALLOW con la fuente.
"""
import glob
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

PATTERNS = [
    # número con separador de miles: 10,000 · 10.000 · 10 000 (no precios $1,299 ni ids)
    ("cifra de miles", re.compile(r"(?<![\w$#./:=-])\d{1,3}(?:[,.   ]\d{3})+(?![\d,.])")),
    # contador con «+»: +10 · +500 · 10k+ · 10000+ (no teléfonos +52)
    ("contador +N", re.compile(r"(?<![\w+])\+\s?(?!52\b)\d{2,}(?:[,.\s]\d{3})*\s*(?:k\b|mil\b)?(?![\d)])")),
    # 100+ · 10k+ · 10 mil+ (no rangos de edad «46+»)
    ("contador N+", re.compile(r"(?<![\w$.#-])(?:\d{3,}|\d{1,3}(?:[,.]\d{3})+|\d+\s*(?:k|mil))\s*\+")),
    ("miles/cientos de", re.compile(r"\b(?:miles|cientos|millones)\s+de\b", re.I)),
    ("N personas ya…", re.compile(r"\b(?:hombres|mujeres|clientes|clientas|pacientes|usuari[oa]s|personas)\s+(?:ya\s+)?(?:empezaron|confían|confian|eligen|eligieron|usan|tratad[oa]s|satisfech[oa]s)\b", re.I)),
    ("evaluaciones/consultas realizadas", re.compile(r"\b(?:evaluaciones|consultas|pedidos|tratamientos)\s+(?:realizad|atendid|entregad)[oa]s\b", re.I)),
    ("calificación/reseñas", re.compile(r"aggregateRating|ratingValue|reviewCount|★|⭐|\b\d(?:[.,]\d)?\s*/\s*5\b|\b\d(?:[.,]\d)?\s+estrellas\b", re.I)),
]
ALLOW = []  # (archivo, texto exacto) con fuente documentada


RAW = [("data-count de miles", re.compile(r"data-count=\"\d{4,}\""))]
# en código (JS) solo se miran los textos entre comillas, y sin el separador de miles con espacio
CODE_SKIP = {"cifra de miles"}
CODE_EXTRA = [("cifra de miles", re.compile(r"(?<![\w$#./:=-])\d{1,3}(?:[,.]\d{3})+(?![\d,.])"))]


def public_files():
    pats = ["*.html", "llms.txt", "llms-full.txt", "sitemap.xml", "robots.txt", "manifest.webmanifest",
            "assets/*.js", "assets/**/*.js", "assets/*.json"]
    out = set()
    for p in pats:
        out.update(glob.glob(os.path.join(ROOT, p), recursive=True))
    return sorted(os.path.relpath(p, ROOT) for p in out)


ATTR = re.compile(r"\b(?:content|alt|title|aria-label|placeholder|value)=\"([^\"]*)\"", re.I)
STR = re.compile(r"'((?:[^'\\\n]|\\.)*)'|\"((?:[^\"\\\n]|\\.)*)\"|`((?:[^`\\]|\\.)*)`", re.S)


def html_parts(html):
    """(texto visible + atributos de texto + JSON-LD, código JS inline)"""
    code, text = [], []
    def keep_script(m):
        if "ld+json" in m.group(1):
            text.append(m.group(2))
        else:
            code.append(m.group(2))
        return " "
    h = re.sub(r"<script([^>]*)>(.*?)</script>", keep_script, html, flags=re.S | re.I)
    h = re.sub(r"<style.*?</style>|<svg.*?</svg>|<!--.*?-->", " ", h, flags=re.S | re.I)
    text.extend(ATTR.findall(h))
    text.append(re.sub(r"<[^>]+>", " ", h))
    return "\n".join(text), "\n".join(code)


def js_strings(code):
    out = []
    for m in STR.finditer(code):
        sx = next(g for g in m.groups() if g is not None)
        if re.search(r"[{};]\s*$|^[.#@][\w-]", sx.strip()):  # CSS dentro de strings
            continue
        out.append(re.sub(r"<[^>]+>", " ", sx))
    return "\n".join(out)


def scan_text(name, text, code=False):
    hits = []
    pats = [p for p in PATTERNS if not (code and p[0] in CODE_SKIP)] + (CODE_EXTRA if code else [])
    for n, line in enumerate(text.splitlines(), 1):
        for label, rx in pats:
            for m in rx.finditer(line):
                if any(a[0] == name and a[1] in line for a in ALLOW):
                    continue
                hits.append(f"{name}: {label} «{m.group(0).strip()}» → {' '.join(line.split())[:110]}")
    return hits


def scan(name, raw):
    hits = []
    for label, rx in RAW:
        hits += [f"{name}: {label} «{m.group(0)}»" for m in rx.finditer(raw)]
    if name.endswith(".js"):
        return hits + scan_text(name, js_strings(raw), code=True)
    if name.endswith(".html") or raw.lstrip().startswith("<"):
        text, code = html_parts(raw)
        return hits + scan_text(name, text) + scan_text(name, js_strings(code), code=True)
    return hits + scan_text(name, raw)


def main():
    if len(sys.argv) > 2 and sys.argv[1] == "--url":
        import urllib.request
        req = urllib.request.Request(sys.argv[2], headers={"User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 14_0) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.0 Safari/605.1.15"})
        files = [(sys.argv[2], urllib.request.urlopen(req, timeout=30).read().decode("utf-8", "replace"))]
    else:
        files = [(rel, open(os.path.join(ROOT, rel), encoding="utf-8", errors="replace").read()) for rel in public_files()]
    hits = [h for name, text in files for h in scan(name, text)]
    for h in hits:
        print(h)
    if hits:
        print(f"\nFAIL: {len(hits)} cifra(s) o prueba social sin respaldo")
        return 1
    print(f"OK: {len(files)} archivo(s) públicos sin contadores ni prueba social inventada")
    return 0


if __name__ == "__main__":
    sys.exit(main())
