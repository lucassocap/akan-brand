/* Footer AKAN unificado — un solo lugar, idéntico en todas las páginas.
   Uso: <div id="akan-footer"></div> + <script src="assets/footer.js"></script> */
(function () {
  var css = `
  #akan-footer{background:#0B0D0E;color:rgba(241,244,245,.66);padding:64px 0 36px;font-size:15px;
    font-family:'Inter Tight',system-ui,sans-serif;border-top:1px solid #1E2326}
  #akan-footer .afwrap{max-width:1180px;margin:0 auto;padding:0 20px}
  #akan-footer .afgrid{display:grid;gap:36px;grid-template-columns:1fr 1fr}
  @media(min-width:900px){#akan-footer .afgrid{grid-template-columns:2fr 1fr 1fr 1fr}}
  #akan-footer .afbrand{grid-column:1/-1}
  @media(min-width:900px){#akan-footer .afbrand{grid-column:auto}}
  #akan-footer .aflogo{display:block;width:72px;height:26px;background:#F1F4F5;font-size:0;
    -webkit-mask:url(/assets/brand/akan-wordmark.svg) left center/contain no-repeat;mask:url(/assets/brand/akan-wordmark.svg) left center/contain no-repeat}
  #akan-footer .afbrand p{margin-top:16px;max-width:320px;font-size:14.5px;line-height:1.6}
  #akan-footer .afbrand b{color:#F1F4F5}
  #akan-footer h5{color:#3BE38E;font-size:14px;font-weight:600;margin:0 0 16px}
  #akan-footer ul{list-style:none;display:flex;flex-direction:column;gap:11px;margin:0;padding:0}
  #akan-footer a{color:rgba(241,244,245,.66);text-decoration:none;transition:color .2s}
  #akan-footer a:hover{color:#F1F4F5}
  #akan-footer .afreg{margin-top:44px;border:1px solid #262C30;border-radius:8px;padding:14px 16px;font-size:13px;line-height:1.55}
  #akan-footer .afbottom{margin-top:20px;display:flex;flex-wrap:wrap;gap:10px 20px;justify-content:space-between;font-size:13px;color:rgba(241,244,245,.45)}
  `;
  var html = `
  <div class="afwrap">
    <div class="afgrid">
      <div class="afbrand">
        <div class="aflogo">AKAN</div>
        <p><b>La plataforma de salud del hombre mexicano.</b><br>Cabello y desempeño sexual: tratamiento médico real, médicos con cédula y entrega discreta a todo México.</p>
      </div>
      <div>
        <h5>Tratamientos</h5>
        <ul>
          <li><a href="tienda.html#cabello">Caída de cabello</a></li>
          <li><a href="tienda.html#desempeno">Desempeño sexual</a></li>
          <li><a href="tienda.html#cuidado">Cuidado diario</a></li>
          <li><a href="tienda.html"><b>Tienda completa →</b></a></li>
          <li><a href="perfil.html">Mi cuenta (Mi AKAN)</a></li>
        </ul>
      </div>
      <div>
        <h5>Nosotros</h5>
        <ul>
          <li><a href="index.html#como">Cómo funciona</a></li>
          <li><a href="index.html#medicos">Nuestros médicos</a></li>
          <li><a href="faq.html">Preguntas frecuentes</a></li>
          <li><a href="index.html#privacidad">Privacidad y discreción</a></li>
          <li><a href="brand.html">Manual de marca</a></li>
        </ul>
      </div>
      <div>
        <h5>Legal</h5>
        <ul>
          <li><a href="legal.html#privacidad">Aviso de privacidad</a></li>
          <li><a href="legal.html#terminos">Términos y condiciones</a></li>
          <li><a href="legal.html#consentimiento">Consentimiento informado</a></li>
          <li><a href="legal.html#devoluciones">Devoluciones</a></li>
          <li><a href="legal.html#cookies">Cookies y medición</a></li>
          <li><a href="legal.html#cookies" data-akan-consent-open>Preferencias de cookies</a></li>
        </ul>
      </div>
    </div>
    <div class="afreg">Servicio de orientación médica a distancia. El tratamiento, si procede, lo decide el médico con cédula profesional vigente; los medicamentos se surten solo con receta. Consulte a su médico.</div>
    <div class="afbottom">
      <span>© 2026 VITRUVIAN, S.A.S. · Confidencial. Sin filas. A tu puerta.</span>
      <span>Un servicio de <a href="https://vitruvianlive.com">Vitruvian</a> · <a href="https://vitruvianlive.com/informacion-sanitaria.html">Información sanitaria</a></span>
      <span>Este sitio no sustituye la consulta médica presencial.</span>
    </div>
  </div>`;
  var s = document.createElement('style'); s.textContent = css; document.head.appendChild(s);
  var mount = document.getElementById('akan-footer');
  if (mount) mount.innerHTML = html;
})();
