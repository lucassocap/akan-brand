/* AKAN — E2E del ciclo «evaluación → médico → pago» (contrato v1.9) contra un
   Odoo REAL local (nunca prod). Recorre quiz.html como un paciente, revisa el
   lead en Odoo, indica el plan como la médica (wizard por JSON-RPC) y abre
   perfil.html#c=<código> en un navegador LIMPIO (como el de Instagram tras
   cerrarse) para ver el plan con su precio y el botón de pago.

   Uso:
     NODE_PATH=<node_modules con playwright> \
     SITE=http://127.0.0.1:8089 API=http://127.0.0.1:8797 DB=ci_flujo \
     DOCTOR=medico@… DOCTOR_PW=… PRODUCT=E2E-RX [SHOTS=dir] node scripts/e2e_evaluacion.js
*/
const { chromium } = require('playwright');
const assert = require('assert');

const SITE = process.env.SITE || 'http://127.0.0.1:8089';
const API = process.env.API || 'http://127.0.0.1:8797';
const DB = process.env.DB || 'ci_flujo';
const DOCTOR = process.env.DOCTOR, DOCTOR_PW = process.env.DOCTOR_PW;
const PRODUCT = process.env.PRODUCT || 'E2E-RX';  // PRICE = precio esperado en el perfil
const SHOTS = process.env.SHOTS || '';
const MOLECULES = /finasterid|minoxidil|sildenafil|tadalafil|dutasterid|ketoconazol/i;
if (/railway\.app|soyakan\.com|erp\./.test(API)) throw new Error('E2E solo contra un Odoo local');

let rpcId = 0;
async function rpc(service, method, args) {
  const r = await fetch(API + '/jsonrpc', { method: 'POST', headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ jsonrpc: '2.0', method: 'call', id: ++rpcId, params: { service, method, args } }) });
  const j = await r.json();
  if (j.error) throw new Error(JSON.stringify(j.error.data && j.error.data.message || j.error));
  return j.result;
}
const kw = (uid, model, method, args, kwargs = {}) =>
  rpc('object', 'execute_kw', [DB, uid, DOCTOR_PW, model, method, args, kwargs]);

(async () => {
  const email = `e2e-${Date.now()}@test.mx`;
  const browser = await chromium.launch();
  const ctx = await browser.newContext({ viewport: { width: 390, height: 844 } });
  await ctx.addInitScript(api => { try { localStorage.setItem('AKAN_API', api);
    localStorage.setItem('consent_v1', JSON.stringify({ v: 1, ts: Date.now(), analytics: false, ads: false })); } catch (e) {} }, API);
  const page = await ctx.newPage();
  const progress = [];
  page.on('request', r => { if (r.url().includes('/akan/api/quiz/progress')) progress.push(r.postData()); });
  const errors = [];
  page.on('pageerror', e => errors.push(e.message));

  // 1) Quiz: rama cabello, primera opción; en preguntas múltiples «ninguna».
  await page.goto(SITE + '/quiz.html?noanim');
  for (let i = 0; i < 30; i++) {
    if (await page.$('form input[name=name]')) break;
    const kind = await page.evaluate(() => {
      const cur = document.getElementById('screens').dataset.current;
      return (typeof FLOW !== 'undefined' && FLOW[cur] && FLOW[cur].type) || cur;
    });
    if (kind === 'multi') {
      const opts = await page.$$('.screen.on .opt');
      await opts[opts.length - 1].click();
      await page.click('.screen.on .next-wrap button');
    } else if (await page.$('.screen.on .opt')) {
      await page.click('.screen.on .opt');
    } else {
      await page.click('.screen.on .btn-cta');
    }
    await page.waitForTimeout(450);
  }
  await page.fill('input[name=name]', 'Paciente Prueba E2E');
  await page.fill('input[name=phone]', '5512345678');
  await page.fill('input[name=email]', email);
  await page.selectOption('select[name=state]', 'Jalisco');
  await page.fill('input[name=birthdate]', '1990-01-01');
  await page.check('input[name=consent_health]');
  await page.waitForTimeout(1200); // guardado parcial (debounce 800 ms)
  assert(progress.some(b => b && b.includes(email)), 'no hubo guardado parcial con contacto');
  assert(progress.some(b => b && !b.includes('@')), 'no hubo avance sin datos');
  await page.click('form button[type=submit]');
  await page.waitForSelector('text=con el médico', { timeout: 20000 });
  const body = await page.textContent('body');
  const m = body.match(/código de acceso a Mi AKAN: ([0-9A-Z]{5}-[0-9A-Z]{5})/);
  assert(m, 'la pantalla final no muestra el código de acceso');
  const code = m[1];
  const href = await page.getAttribute('a:has-text("Entrar a Mi AKAN")', 'href');
  assert.strictEqual(href, 'perfil.html#c=' + code.replace('-', ''));
  if (SHOTS) await page.screenshot({ path: `${SHOTS}/akan-quiz-final.png`, fullPage: true });
  console.log('ok quiz → lead con código', code.slice(0, 2) + '…');

  // 2) Odoo: lead «recibida», en la cola de la médica, con consentimiento.
  const uid = await rpc('common', 'login', [DB, DOCTOR, DOCTOR_PW]);
  assert(uid, 'login de la médica falló');
  const [lead] = await kw(uid, 'crm.lead', 'search_read', [[['email_from', '=', email]]],
    { fields: ['id', 'x_akan_eval_state', 'x_akan_consent_health', 'activity_ids', 'x_akan_brand'] });
  assert(lead, 'el lead no llegó a Odoo');
  assert.strictEqual(lead.x_akan_eval_state, 'recibida');
  assert(lead.x_akan_consent_health, 'sin consentimiento de salud');
  assert(lead.activity_ids.length >= 1, 'sin actividad para la médica');
  console.log('ok Odoo: lead', lead.id, 'recibida + actividad');

  // 3) Perfil en un navegador LIMPIO con el enlace durable (#c=).
  const ctx2 = await browser.newContext({ viewport: { width: 390, height: 844 } });
  await ctx2.addInitScript(api => { try { localStorage.setItem('AKAN_API', api);
    localStorage.setItem('consent_v1', JSON.stringify({ v: 1, ts: Date.now(), analytics: false, ads: false })); } catch (e) {} }, API);
  const p2 = await ctx2.newPage();
  const meReqs = [];
  p2.on('request', r => { if (r.url().includes('/akan/api/')) meReqs.push(r.url()); });
  await p2.goto(SITE + '/perfil.html?noanim#c=' + code.replace('-', ''));
  await p2.waitForSelector('#evalCard', { timeout: 20000 });
  assert(!p2.url().includes('#c='), 'el código quedó en la URL');
  assert(meReqs.every(u => !u.includes('token=')), 'el token viajó en la URL');
  let card = await p2.textContent('#evalCard');
  assert(/Recibida/.test(card), 'perfil no muestra «Recibida»: ' + card);
  console.log('ok perfil (#c=) muestra la evaluación recibida');

  // 4) La médica indica el plan (wizard, como en el back-office).
  const [prod] = await kw(uid, 'product.product', 'search_read', [[['default_code', '=', PRODUCT]]], { fields: ['id'] });
  const wiz = await kw(uid, 'akan.eval.plan.wizard', 'create',
    [{ lead_id: lead.id, cadence: 'monthly', line_ids: [[0, 0, { product_id: prod.id, qty: 1 }]] }],
    { context: { default_lead_id: lead.id } });
  await kw(uid, 'akan.eval.plan.wizard', 'action_confirm', [[wiz]]);
  const [lead2] = await kw(uid, 'crm.lead', 'read', [[lead.id]], { fields: ['x_akan_eval_state', 'x_akan_eval_order_id'] });
  assert.strictEqual(lead2.x_akan_eval_state, 'plan_indicado');
  const [order] = await kw(uid, 'sale.order', 'read', [[lead2.x_akan_eval_order_id[0]]],
    { fields: ['name', 'source_id', 'x_akan_consent_health', 'opportunity_id'] });  // la médica no ve montos
  assert.strictEqual(order.opportunity_id[0], lead.id);
  assert(order.x_akan_consent_health, 'la orden no copió el consentimiento');
  console.log('ok médica indicó plan → orden', order.name);

  // 5) Perfil: plan con precio y botón de pago, sin nombre de medicamento.
  await p2.reload();
  await p2.waitForSelector('#evalCard a:has-text("Pagar mi plan")', { timeout: 20000 });
  card = await p2.textContent('#evalCard');
  assert(card.includes('Plan listo'), 'sin «Plan listo»');
  assert(card.includes('$' + (process.env.PRICE || '549')), 'sin precio: ' + card);
  const dom = await p2.content();
  assert(!MOLECULES.test(dom.replace(/<script[\s\S]*?<\/script>/g, '')), 'molécula en el perfil');
  if (SHOTS) await p2.screenshot({ path: `${SHOTS}/akan-perfil-plan.png`, fullPage: true });
  console.log('ok perfil muestra el plan con precio y «Pagar mi plan»');

  assert.deepStrictEqual(errors, [], 'errores JS: ' + errors.join(' | '));
  await browser.close();
  console.log('E2E AKAN OK');
})().catch(e => { console.error('E2E FALLÓ:', e.message); process.exit(1); });
