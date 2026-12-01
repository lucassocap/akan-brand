#!/usr/bin/env python3
"""
AKAN — kit de descargas de la marca (diseño A «Discreto premium», 30-nov-2026).
Mismo estándar que el manual de RELANSA (relansa-brand/scripts/descargas/build.py).

Pipeline  assets → build → pdf → zip → build:
  1. assets  logos (wordmark y monograma) en SVG + EPS desde assets/brand/akan-wordmark.svg;
             íconos de la app (favicon, apple-touch, PWA 192/512/maskable); fuentes OFL.
  2. build   PNG transparentes 4000/1000 px y PDF vectorial (Chromium headless, render.mjs);
             inyecta la sección «Descargas» en brand.html.
  3. pdf     manual imprimible scripts/manual-pdf.html → assets/brand/AKAN-manual-de-marca-v2.pdf
  4. zip     AKAN-kit-de-marca.zip = logos + fuentes + manual + LEEME.txt
  5. build   reescribe manifest.json y brand.html con los tamaños finales.

Uso (desde la raíz del repo):
  uv venv /tmp/venv-akan --python 3.12 && uv pip install --python /tmp/venv-akan/bin/python -r scripts/descargas/requirements.txt
  /tmp/venv-akan/bin/python scripts/descargas/build.py
Requiere Node + Playwright (render.mjs; ver PW_FROM) y red solo la primera vez (fuentes).
"""
from __future__ import annotations

import json
import os
import re
import subprocess
import sys
import tempfile
import urllib.request
import zipfile
from pathlib import Path

from svgelements import SVG, Close, CubicBezier, Line, Move, Path as SvgPath, QuadraticBezier, Arc

ROOT = Path(__file__).resolve().parents[2]
BRAND = ROOT / "assets" / "brand"
WM_SRC = BRAND / "akan-wordmark.svg"
OUT = BRAND / "descargas"
LOGOS = OUT / "logos"
FUENTES = OUT / "fuentes"
MANUAL = BRAND / "AKAN-manual-de-marca-v2.pdf"
MANIFEST = OUT / "manifest.json"
KIT = OUT / "AKAN-kit-de-marca.zip"
RENDER = Path(__file__).with_name("render.mjs")
VERSION = "v2.0"

# ---------------------------------------------------------------- color (fuente: assets/theme.css)
COLORS = {
    "grafito": "#0B0D0E",
    "grafito-2": "#14181A",
    "verde": "#3BE38E",
    "verde-texto": "#0B7A46",
    "verde-tinta": "#062114",
    "niebla": "#F3F5F6",
    "blanco": "#F1F4F5",
}

# viewBox del wordmark y recorte del monograma (la «A» sola, sin el remate de la K)
WM_W, WM_H = 2017, 727
MONO_VB = (0, 40, 545, 640)                       # x, y, w, h en unidades del wordmark
MONO_CLIP = "M0 0H470V150H545V727H0Z"             # quita la astilla superior de la K


def wm_group(color: str) -> str:
    t = WM_SRC.read_text()
    g = re.search(r"<g .*</g>", t, re.S).group(0)
    return g.replace('fill="currentColor"', f'fill="{color}"')


def svg_wordmark(color: str) -> str:
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {WM_W} {WM_H}" '
            f'width="{WM_W}" height="{WM_H}" role="img" aria-label="AKAN">{wm_group(color)}</svg>\n')


def svg_monogram(fg: str, bg: str | None, size: int = 512, pad: float = .16, radius: int = 0) -> str:
    x, y, w, h = MONO_VB
    inner = size * (1 - 2 * pad)
    tile = (f'<rect width="{size}" height="{size}" rx="{radius}" fill="{bg}"/>' if bg else "")
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {size} {size}" width="{size}" height="{size}" '
            f'role="img" aria-label="AKAN">{tile}'
            f'<svg x="{size*pad:.1f}" y="{size*pad:.1f}" width="{inner:.1f}" height="{inner:.1f}" '
            f'viewBox="{x} {y} {w} {h}" preserveAspectRatio="xMidYMid meet">'
            f'<defs><clipPath id="c"><path d="{MONO_CLIP}"/></clipPath></defs>'
            f'<g clip-path="url(#c)">{wm_group(fg)}</g></svg></svg>\n')


# ---------------------------------------------------------------- EPS (vector puro, RGB)
def _rgb(hexcol: str) -> str:
    h = hexcol.lstrip("#")
    return " ".join(f"{int(h[i:i+2], 16)/255:.4f}" for i in (0, 2, 4))


def write_eps(svg_text: str, path: Path, w: float, h: float, clip: str | None = None) -> None:
    """Convierte el SVG (rect de fondo + paths) a EPS. clip = path SVG en coords del documento."""
    with tempfile.NamedTemporaryFile("w", suffix=".svg", delete=False) as f:
        f.write(svg_text)
        tmp = f.name
    doc = SVG.parse(tmp, reify=True)
    os.unlink(tmp)
    ps = ["%!PS-Adobe-3.0 EPSF-3.0", f"%%BoundingBox: 0 0 {int(round(w))} {int(round(h))}",
          f"%%HiResBoundingBox: 0 0 {w:.2f} {h:.2f}", "%%Title: AKAN", "%%Creator: akan-brand build.py",
          "%%EndComments", "gsave", f"0 {h:.2f} translate 1 -1 scale"]

    def emit(p: SvgPath) -> list[str]:
        out = []
        for seg in p:
            if isinstance(seg, Move):
                out.append(f"{seg.end.x:.2f} {seg.end.y:.2f} moveto")
            elif isinstance(seg, Line):
                out.append(f"{seg.end.x:.2f} {seg.end.y:.2f} lineto")
            elif isinstance(seg, CubicBezier):
                out.append(f"{seg.control1.x:.2f} {seg.control1.y:.2f} {seg.control2.x:.2f} {seg.control2.y:.2f} "
                           f"{seg.end.x:.2f} {seg.end.y:.2f} curveto")
            elif isinstance(seg, QuadraticBezier):
                s, c, e = seg.start, seg.control, seg.end
                c1 = (s.x + 2/3*(c.x-s.x), s.y + 2/3*(c.y-s.y)); c2 = (e.x + 2/3*(c.x-e.x), e.y + 2/3*(c.y-e.y))
                out.append(f"{c1[0]:.2f} {c1[1]:.2f} {c2[0]:.2f} {c2[1]:.2f} {e.x:.2f} {e.y:.2f} curveto")
            elif isinstance(seg, Arc):
                for cb in seg.as_cubic_curves():
                    out.append(f"{cb.control1.x:.2f} {cb.control1.y:.2f} {cb.control2.x:.2f} {cb.control2.y:.2f} "
                               f"{cb.end.x:.2f} {cb.end.y:.2f} curveto")
            elif isinstance(seg, Close):
                out.append("closepath")
        return out

    shapes = [e for e in doc.elements() if isinstance(e, SvgPath) or e.__class__.__name__ == "Rect"]
    for i, e in enumerate(shapes):
        fill = e.fill
        if fill is None or fill.value is None:
            continue
        p = SvgPath(e) if not isinstance(e, SvgPath) else e
        if clip and i > 0:   # el fondo (i=0) no se recorta
            ps.append("gsave newpath")
            ps += emit(SvgPath(clip))
            ps.append("clip newpath")
        ps.append(f"{_rgb(fill.hex)} setrgbcolor newpath")
        ps += emit(p)
        ps.append("eofill")
        if clip and i > 0:
            ps.append("grestore")
    ps += ["grestore", "showpage", "%%EOF"]
    path.write_text("\n".join(ps) + "\n")


def mono_clip_doc(size: int = 512, pad: float = .16) -> str:
    """El recorte del monograma llevado a coordenadas del documento (para el EPS)."""
    x, y, w, h = MONO_VB
    inner = size * (1 - 2 * pad)
    s = min(inner / w, inner / h)
    ox = size * pad + (inner - w * s) / 2 - x * s
    oy = size * pad + (inner - h * s) / 2 - y * s
    pts = [(0, 0), (470, 0), (470, 150), (545, 150), (545, 727), (0, 727)]
    d = "M" + " L".join(f"{ox + px*s:.2f} {oy + py*s:.2f}" for px, py in pts) + " Z"
    return d


# ---------------------------------------------------------------- catálogo
def human(n: int) -> str:
    return f"{n/1024/1024:.1f} MB" if n > 1024 * 1024 else f"{max(1, round(n/1024))} KB"


def rel(p: Path) -> str:
    return "/" + p.relative_to(ROOT).as_posix()


LOGO_SET = [
    # slug, título, descripción, variantes [(vslug, etiqueta, fondo de muestra, svg, w, h, clip?)]
    ("wordmark", "Wordmark", "AKAN con su A de remate largo. Firma principal: web, empaque, anuncios.", [
        ("grafito", "Grafito", "light", lambda: svg_wordmark(COLORS["grafito"]), WM_W, WM_H, False),
        ("blanco", "Blanco", "dark", lambda: svg_wordmark(COLORS["blanco"]), WM_W, WM_H, False),
        ("verde", "Verde vivo", "dark", lambda: svg_wordmark(COLORS["verde"]), WM_W, WM_H, False),
    ]),
    ("monograma", "Monograma", "La A sola. Avatares, favicon, sello, caja sin marca (solo por dentro).", [
        ("verde-sobre-grafito", "Verde sobre grafito", "light", lambda: svg_monogram(COLORS["verde"], COLORS["grafito"]), 512, 512, True),
        ("grafito-sobre-verde", "Grafito sobre verde", "light", lambda: svg_monogram(COLORS["grafito"], COLORS["verde"]), 512, 512, True),
        ("grafito", "Grafito, sin fondo", "light", lambda: svg_monogram(COLORS["grafito"], None, pad=.04), 512, 512, True),
        ("blanco", "Blanco, sin fondo", "dark", lambda: svg_monogram(COLORS["blanco"], None, pad=.04), 512, 512, True),
    ]),
]


def build_logos(jobs: list) -> list[dict]:
    LOGOS.mkdir(parents=True, exist_ok=True)
    out = []
    for slug, title, desc, variants in LOGO_SET:
        vs = []
        for vslug, label, bgk, make, w, h, clip in variants:
            base = LOGOS / f"akan-{slug}-{vslug}"
            svg = make()
            Path(f"{base}.svg").write_text(svg)
            pad = .04 if "sin fondo" in label else .16
            write_eps(svg, Path(f"{base}.eps"), w, h, mono_clip_doc(pad=pad) if clip else None)
            pdf_w = 600 if slug == "wordmark" else 400
            jobs.append({"svg": f"{base}.svg", "w": w, "h": h,
                         "png": [[f"{base}-4000px.png", 4000], [f"{base}-1000px.png", 1000]]})
            jobs.append({"svg": f"{base}.svg", "w": pdf_w, "h": round(pdf_w * h / w), "pdf": f"{base}.pdf"})
            vs.append({"slug": vslug, "label": label, "bg": bgk, "preview": rel(Path(f"{base}.svg")),
                       "files": [(fmt, Path(f"{base}{ext}")) for fmt, ext in
                                 (("SVG", ".svg"), ("PDF", ".pdf"), ("EPS", ".eps"),
                                  ("PNG 4000", "-4000px.png"), ("PNG 1000", "-1000px.png"))]})
        out.append({"slug": slug, "title": title, "description": desc, "variants": vs})
    return out


def build_app_icons(jobs: list) -> None:
    """favicon + íconos PWA con el monograma (verde sobre grafito)."""
    fav = svg_monogram(COLORS["verde"], COLORS["grafito"], size=64, pad=.14, radius=14)
    (ROOT / "favicon.svg").write_text(fav)
    full = svg_monogram(COLORS["verde"], COLORS["grafito"], size=512, pad=.16)
    mask = svg_monogram(COLORS["verde"], COLORS["grafito"], size=512, pad=.26)   # zona segura maskable
    tmpdir = Path(tempfile.mkdtemp())
    (tmpdir / "full.svg").write_text(full)
    (tmpdir / "mask.svg").write_text(mask)
    jobs.append({"svg": str(ROOT / "favicon.svg"), "w": 64, "h": 64, "png": [[str(ROOT / "favicon-32.png"), 32]]})
    jobs.append({"svg": str(tmpdir / "full.svg"), "w": 512, "h": 512, "bg": COLORS["grafito"],
                 "png": [[str(ROOT / "icon-512.png"), 512], [str(ROOT / "icon-192.png"), 192],
                         [str(ROOT / "apple-touch-icon.png"), 180]]})
    jobs.append({"svg": str(tmpdir / "mask.svg"), "w": 512, "h": 512, "bg": COLORS["grafito"],
                 "png": [[str(ROOT / "icon-maskable-512.png"), 512]]})


FONTS = {
    "Inter-Tight": ("Inter Tight", "display y texto", "ofl/intertight",
                    ["InterTight%5Bwght%5D.ttf", "InterTight-Italic%5Bwght%5D.ttf", "OFL.txt"]),
    "JetBrains-Mono": ("JetBrains Mono", "datos y cifras", "ofl/jetbrainsmono",
                       ["JetBrainsMono%5Bwght%5D.ttf", "JetBrainsMono-Italic%5Bwght%5D.ttf", "OFL.txt"]),
}


def build_fonts() -> list[dict]:
    FUENTES.mkdir(parents=True, exist_ok=True)
    out = []
    for slug, (name, role, gpath, files) in FONTS.items():
        d = ROOT / ".cache" / "fuentes" / slug          # TTF sueltos fuera de git; se publica el ZIP
        d.mkdir(parents=True, exist_ok=True)
        for fn in files:
            local = d / urllib.request.unquote(fn)
            if not local.exists():
                url = f"https://raw.githubusercontent.com/google/fonts/main/{gpath}/{fn}"
                with urllib.request.urlopen(url, timeout=60) as r:
                    local.write_bytes(r.read())
        z = FUENTES / f"AKAN-fuente-{slug}.zip"
        with zipfile.ZipFile(z, "w", zipfile.ZIP_DEFLATED) as zf:
            for f in sorted(d.iterdir()):
                zf.write(f, f"{slug}/{f.name}")
        out.append({"slug": slug, "name": name, "role": role, "license": "SIL Open Font License 1.1",
                    "path": rel(z), "size": human(z.stat().st_size)})
    return out


def leeme() -> str:
    c = COLORS
    return f"""AKAN — Kit de marca {VERSION} (diseño A «Discreto premium», elegido el 30-nov-2026)
==========================================================================================

Contenido
  logos/      wordmark y monograma — SVG, PDF y EPS vectoriales + PNG transparente 4000 y 1000 px
  fuentes/    Inter Tight y JetBrains Mono (SIL Open Font License 1.1, uso comercial libre)
  AKAN-manual-de-marca-{VERSION}.pdf  el manual imprimible
  Manual vivo: https://soyakan.com/brand.html

Qué archivo usar
  .svg   web, apps, pantallas
  .pdf   imprenta digital, documentos, presentaciones
  .eps   imprenta tradicional, serigrafía, rotulación (RGB; convertir a CMYK/Pantone en el RIP)
  .png   redes, correo, Office; 4000 px para impresión grande, 1000 px para pantalla

Color
  Grafito       {c['grafito']}   fondo principal, texto
  Verde vivo    {c['verde']}   acento y botones (texto encima: {c['verde-tinta']})
  Verde texto   {c['verde-texto']}   enlaces y acentos sobre fondo claro
  Niebla        {c['niebla']}   fondo claro
  Blanco        {c['blanco']}   texto sobre grafito

Reglas rápidas
  - Área de protección: la altura de la A del wordmark, alrededor de todo el logo.
  - Tamaño mínimo: wordmark 64 px / 18 mm de ancho; monograma 24 px / 8 mm.
  - No deformar, no rotar, no contornear, no poner sombras ni degradados.
  - Verde vivo nunca como texto sobre fondo claro (no se lee): usar Verde texto.
  - La caja de envío va SIN marca por fuera. El logo solo va por dentro.
  - Nada de nombres, fotos o precios de medicamentos de receta en piezas públicas;
    sin testimonios, sin antes y después, sin promesas de resultado (COFEPRIS).
"""


def build_downloads_html(m: dict) -> str:
    def files_html(files):
        return "".join(f'<a href="{f["path"]}" download>{f["format"]}<small>{f["size"]}</small></a>' for f in files)
    logos = ""
    for g in m["logos"]:
        cards = "".join(
            f'<div class="dl-card"><div class="dl-prev {v["bg"]}"><img src="{v["preview"]}" alt="AKAN {g["title"]} {v["label"]}" width="160" height="80"></div>'
            f'<b>{v["label"]}</b><div class="dl-files">{files_html(v["files"])}</div></div>' for v in g["variants"])
        logos += f'<h3>{g["title"]}</h3><p class="dl-desc">{g["description"]}</p><div class="dl-grid">{cards}</div>'
    fonts = "".join(f'<a class="dl-font" href="{f["path"]}" download><b>{f["name"]}</b><span>{f["role"]} · {f["license"]}</span><small>ZIP · {f["size"]}</small></a>' for f in m["fonts"])
    return (f'<div class="dl-top"><a class="btn" href="{m["kit"]["path"]}" download>Kit completo (ZIP · {m["kit"]["size"]})</a>'
            f'<a class="btn ghost" href="{m["manual"]["path"]}" download>Manual en PDF ({m["manual"]["size"]})</a>'
            f'<a class="btn ghost" href="{m["leeme"]["path"]}">LEEME.txt</a></div>'
            f'{logos}<h3>Fuentes</h3><div class="dl-fonts">{fonts}</div>')


def inject(html_path: Path, block: str) -> None:
    t = html_path.read_text()
    a, b = "<!-- descargas:inicio -->", "<!-- descargas:fin -->"
    if a not in t:
        raise SystemExit(f"falta el ancla {a} en {html_path.name}")
    i, j = t.index(a) + len(a), t.index(b)
    html_path.write_text(t[:i] + "\n" + block + "\n" + t[j:])


def manual_images() -> None:
    """Fotos del manual a JPG 1200 px (Chromium incrusta los WebP sin comprimir y el PDF pesa 9 MB)."""
    d = ROOT / ".cache" / "manual"
    d.mkdir(parents=True, exist_ok=True)
    for src in (ROOT / "assets" / "photography" / "unsplash").glob("*.webp"):
        out = d / (src.stem + ".jpg")
        if not out.exists():
            subprocess.run(["sips", "-s", "format", "jpeg", "-s", "formatOptions", "72", "-Z", "1200",
                            str(src), "--out", str(out)], check=True, capture_output=True)


def render(jobs: list) -> None:
    with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False) as f:
        json.dump(jobs, f)
        jf = f.name
    subprocess.run(["node", str(RENDER), jf], check=True)
    os.unlink(jf)


def manifest(logos, fonts) -> dict:
    lg = [{**g, "variants": [{**v, "files": [{"format": fmt, "path": rel(p), "size": human(p.stat().st_size)}
                                             for fmt, p in v["files"]]} for v in g["variants"]]} for g in logos]
    lm = OUT / "LEEME.txt"
    return {"version": VERSION,
            "kit": {"path": rel(KIT), "size": human(KIT.stat().st_size) if KIT.exists() else "—"},
            "manual": {"path": rel(MANUAL), "size": human(MANUAL.stat().st_size) if MANUAL.exists() else "—"},
            "leeme": {"path": rel(lm), "size": human(lm.stat().st_size)},
            "logos": lg, "fonts": fonts}


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    # 1 · assets
    jobs: list = []
    logos = build_logos(jobs)
    build_app_icons(jobs)
    fonts = build_fonts()
    (OUT / "LEEME.txt").write_text(leeme())
    # 2 · build (PNG/PDF de logos y descargas en brand.html)
    render(jobs)
    m = manifest(logos, fonts)
    inject(ROOT / "brand.html", build_downloads_html(m))
    # 3 · pdf (manual imprimible)
    manual_images()
    render([{"html": str(ROOT / "scripts" / "manual-pdf.html"), "pdf": str(MANUAL)}])
    # 4 · zip
    with zipfile.ZipFile(KIT, "w", zipfile.ZIP_DEFLATED) as zf:
        for p in sorted(LOGOS.iterdir()):
            zf.write(p, f"AKAN-kit-de-marca/logos/{p.name}")
        for p in sorted(FUENTES.glob("*.zip")):
            zf.write(p, f"AKAN-kit-de-marca/fuentes/{p.name}")
        zf.write(MANUAL, f"AKAN-kit-de-marca/AKAN-manual-de-marca-{VERSION}.pdf")
        zf.write(OUT / "LEEME.txt", "AKAN-kit-de-marca/LEEME.txt")
    # 5 · build final (tamaños reales)
    m = manifest(logos, fonts)
    MANIFEST.write_text(json.dumps(m, ensure_ascii=False, indent=2) + "\n")
    inject(ROOT / "brand.html", build_downloads_html(m))
    total = sum(p.stat().st_size for p in OUT.rglob("*") if p.is_file())
    print(f"ok · kit {m['kit']['size']} · manual {m['manual']['size']} · descargas {human(total)}")


if __name__ == "__main__":
    sys.exit(main())
