#!/usr/bin/env python3
"""AKAN — auditoría «cero moléculas» (CR-03 / CR-08).

Falla (exit 1) si algún archivo PÚBLICO del sitio menciona un medicamento por
molécula o la frase «pre-aprobado». Criterio del CR:
  curl -s https://soyakan.com/ | grep -ci 'minoxidil\\|ketoconazol' = 0
Corre en local sobre el working tree (antes de cada PR) y en CI.
"""
import glob
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FILES = [
    "index.html", "tienda.html", "faq.html", "brand.html", "legal.html",
    "carrito.html", "quiz.html", "perfil.html", "plataforma.html",
    "llms.txt", "llms-full.txt", "sitemap.xml", "robots.txt",
] + sorted(os.path.relpath(p, ROOT) for p in glob.glob(os.path.join(ROOT, "assets", "*.js")))
PATTERN = re.compile(
    r"finasterid|minoxidil|sildenafil|tadalafil|dutasterid|ketoconazol|pre-?aprobad",
    re.IGNORECASE)


def main():
    hits = 0
    for rel in FILES:
        path = os.path.join(ROOT, rel)
        if not os.path.exists(path):
            continue
        with open(path, encoding="utf-8", errors="replace") as f:
            for n, line in enumerate(f, 1):
                m = PATTERN.search(line)
                if m:
                    hits += 1
                    print(f"{rel}:{n}: «{m.group(0)}» → {line.strip()[:120]}")
    if hits:
        print(f"\nFAIL: {hits} mención(es) de medicamento/«pre-aprobado» en archivos públicos")
        return 1
    print(f"OK: {len(FILES)} archivos públicos sin moléculas ni «pre-aprobado»")
    return 0


if __name__ == "__main__":
    sys.exit(main())
