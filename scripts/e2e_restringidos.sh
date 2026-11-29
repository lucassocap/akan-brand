#!/bin/sh
# AKAN — E2E «cero medicamentos» (CR-02/03/04/08) sin Playwright: Chromium
# headless (caché de ms-playwright) + API simulada con la fixture v1.8.
# Uso: sh scripts/e2e_restringidos.sh   (desde la raíz del repo)
set -e
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
TMP="${TMPDIR:-/tmp}/akan-e2e-$$"; mkdir -p "$TMP/site"
CH="$(ls -d "$HOME"/Library/Caches/ms-playwright/chromium-*/chrome-mac-arm64/*.app/Contents/MacOS/* 2>/dev/null | tail -1)"
[ -x "$CH" ] || { echo "sin Chromium headless (ms-playwright); salta"; exit 0; }
cp -R "$ROOT"/*.html "$ROOT"/assets "$TMP/site/"
# el sitio apunta a la API simulada (misma lógica, otra constante)
sed -i '' 's#https://odoo-production-3a20.up.railway.app#http://127.0.0.1:8090#g' "$TMP"/site/tienda.html "$TMP"/site/quiz.html "$TMP"/site/assets/cart.js
python3 "$ROOT/scripts/fixtures/mock_api.py" "$ROOT/scripts/fixtures/products_sample.json" & P1=$!
( cd "$TMP/site" && python3 -m http.server 8089 --bind 127.0.0.1 >/dev/null 2>&1 ) & P2=$!
trap 'kill $P1 $P2 2>/dev/null; rm -rf "$TMP"' EXIT
sleep 1
for page in "tienda.html?noanim" "quiz.html?branch=pelo&noanim" "quiz.html?plan=AKAN-ESENCIAL&noanim" "carrito.html?noanim"; do
  "$CH" --headless=new --no-sandbox --disable-gpu --virtual-time-budget=8000 --dump-dom "http://127.0.0.1:8089/$page" 2>/dev/null > "$TMP/dom.html"
  python3 - "$TMP/dom.html" "$page" <<'PY'
import re,sys
d=open(sys.argv[1],encoding='utf-8').read(); dom=re.sub(r'<script.*?</script>','',d,flags=re.S); page=sys.argv[2]
bad=re.findall(r'(?i)finasterid\w*|minoxidil|sildenafil|tadalafil|dutasterid\w*|ketoconazol|pre-?aprobad\w*',dom)
assert not bad, f"{page}: moléculas en el DOM: {bad}"
if page.startswith('tienda'):
    assert dom.count('aria-disabled="true"')>=3, 'faltan tarjetas restringidas'
    assert dom.count('otc-add')==1 and '$399' in dom and 'no es un medicamento' in dom, 'suplemento sin precio/leyenda'
    assert not any(p in dom for p in ['549','649','$449','$349','749']), 'precio de medicamento visible'
    assert 'Plan Esencial' not in dom and 'Tier Fuerte' not in dom, 'nombre de medicamento visible'
if 'plan=AKAN-ESENCIAL' in page:
    assert 'Último paso' not in dom and '¿A dónde lo mandamos?' not in dom, 'deep-link Rx abrió checkout'
print('ok', page)
PY
done
node "$ROOT/scripts/test_cart.js" "$ROOT/assets/cart.js" >/dev/null && echo "ok cart.js rechaza restringidos"
python3 "$ROOT/scripts/audit_moleculas.py"
python3 "$ROOT/scripts/audit_claims.py"
python3 "$ROOT/scripts/gen_feed.py" --fixture "$ROOT/scripts/fixtures/products_sample.json" --check
