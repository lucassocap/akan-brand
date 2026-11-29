/* ════════════════════════════════════════════════════════════════════
   AKAN — Carrito headless compartido (localStorage)
   Una sola fuente de verdad para tienda · carrito · perfil.
   El carrito vive 100% en el navegador del cliente. Odoo nunca ve un
   carrito a medias — solo recibe la orden ya confirmada en el checkout.
   ════════════════════════════════════════════════════════════════════ */
(function (w) {
  'use strict';
  var KEY = 'akan_cart';
  var API_BASE = (function () {
    try { return localStorage.getItem('AKAN_API') || 'https://odoo-production-3a20.up.railway.app'; }
    catch (e) { return 'https://odoo-production-3a20.up.railway.app'; }
  })();

  /* catálogo OTC base (fallback si la API aún no enriquece imagen/desc).
     code → ficha mínima que el carrito necesita para pintar la línea. */
  var OTC_FALLBACK = {
    'AKAN-SUPL': { code: 'AKAN-SUPL', name: 'Suplemento Capilar', price: 399,
      image_url: 'assets/photography/product/akan_product_family.jpg',
      description: 'Biotina + Zinc. Suplemento alimenticio; este producto no es un medicamento.', is_rx: false, category: 'Cuidado Diario' }
  };
  /* CR-02 (18-nov): medicamentos restringidos. No entran al carrito OTC ni
     con un data-code manipulado: solo se compran tras la consulta médica
     (y /checkout de Odoo los rechaza sin receta, CR-07). */
  var RESTRICTED = {
    'AKAN-MINOX': 1, 'AKAN-SHAMPOO': 1, 'AKAN-DUTA': 1,
    'AKAN-ESENCIAL': 1, 'AKAN-COMPLETO': 1, 'AKAN-KIT': 1,
    'AKAN-SILD': 1, 'AKAN-TADA': 1, 'AKAN-KITCONF': 1
  };
  function isRestricted(item) {
    if (!item) return false;
    var code = String(item.code || '').toUpperCase();
    return !!(RESTRICTED[code] || item.is_rx === true || item.visibility === 'restringido' || item.purchasable === false);
  }

  function read() {
    try {
      var v = JSON.parse(localStorage.getItem(KEY) || '[]');
      if (!Array.isArray(v)) return [];
      /* purga defensiva: productos Itzá (marca hermana, mismo Odoo) que se
         hayan colado al carrito durante la ventana sin filtro de marca, y
         medicamentos restringidos guardados antes del CR-02 */
      return v.filter(function (it) {
        return !String((it && it.code) || '').toUpperCase().startsWith('ITZA-') && !isRestricted(it);
      });
    }
    catch (e) { return []; }
  }
  function write(items) {
    try { localStorage.setItem(KEY, JSON.stringify(items)); } catch (e) {}
    emit();
  }
  function emit() {
    try { w.dispatchEvent(new CustomEvent('akan:cart', { detail: { count: count(), items: read() } })); } catch (e) {}
  }

  function count() { return read().reduce(function (n, l) { return n + (l.qty || 0); }, 0); }
  function total() { return read().reduce(function (s, l) { return s + (l.price || 0) * (l.qty || 0); }, 0); }

  /* agrega N de un producto. item = {code,name,price,image_url,description,...} */
  function add(item, qty) {
    qty = qty || 1;
    if (!item || !item.code) return false;
    if (isRestricted(item)) {
      try { console.warn('AKAN: producto restringido, solo con consulta médica:', item.code); } catch (e) {}
      return false;
    }
    var items = read();
    var found = items.find(function (l) { return l.code === item.code; });
    if (found) { found.qty += qty; }
    else {
      items.push({
        code: item.code,
        name: item.name || item.code,
        price: Number(item.price) || 0,
        qty: qty,
        image_url: item.image_url || (OTC_FALLBACK[item.code] && OTC_FALLBACK[item.code].image_url) || '',
        description: item.description || '',
        category: item.category || ''
      });
    }
    write(items);
    return true;
  }
  function setQty(code, qty) {
    var items = read();
    var l = items.find(function (x) { return x.code === code; });
    if (!l) return;
    l.qty = Math.max(0, qty | 0);
    if (l.qty === 0) items = items.filter(function (x) { return x.code !== code; });
    write(items);
  }
  function remove(code) { write(read().filter(function (l) { return l.code !== code; })); }
  function clear() { write([]); }

  /* construye items[] para POST /akan/api/checkout */
  function checkoutItems() {
    return read().map(function (l) { return { plan_code: l.code, qty: l.qty }; });
  }

  /* ── ícono de carrito en el nav (inyectable) ──
     uso: AkanCart.mountBadge(containerEl) → pinta <a> con contador vivo. */
  function badgeMarkup() {
    var n = count();
    return '<a href="carrito.html" class="akan-cart-btn" aria-label="Tu carrito">' +
      '<svg viewBox="0 0 24 24" fill="none" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">' +
      '<circle cx="9" cy="21" r="1"/><circle cx="20" cy="21" r="1"/>' +
      '<path d="M1 1h4l2.7 13.4a2 2 0 0 0 2 1.6h9.7a2 2 0 0 0 2-1.6L23 6H6"/></svg>' +
      '<span class="akan-cart-count" data-cart-count' + (n ? '' : ' hidden') + '>' + n + '</span></a>';
  }
  function mountBadge(container) {
    if (!container) return;
    container.innerHTML = badgeMarkup();
    var update = function () {
      var c = container.querySelector('[data-cart-count]');
      if (!c) return;
      var n = count();
      c.textContent = n;
      if (n) c.removeAttribute('hidden'); else c.setAttribute('hidden', '');
    };
    w.addEventListener('akan:cart', update);
  }

  w.AkanCart = {
    API_BASE: API_BASE,
    OTC_FALLBACK: OTC_FALLBACK, RESTRICTED: RESTRICTED, isRestricted: isRestricted,
    read: read, add: add, setQty: setQty, remove: remove, clear: clear,
    count: count, total: total, checkoutItems: checkoutItems,
    mountBadge: mountBadge, emit: emit
  };
})(window);
