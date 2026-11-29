# Parrilla del blog AKAN (6 semanas, martes y jueves)

AKAN · soyakan.com · blog en /blog/
Elaborado: 29 nov 2026. Keywords y método de estimación: `docs/keywords-mx.md`.

## 0. Cómo funciona

- Cada artículo es un `.md` en `content/blog/<slug>.md` con frontmatter (`titulo, slug, descripcion, fecha, estado, categoria, keyword, secundarias, volumen_estimado, revisado_por, fuentes, faq`). Formato exacto: el que parsea `scripts/build_blog.py`.
- **Revisión médica obligatoria.** Todo artículo nace con `estado: borrador` y `revisado_por: [pendiente médica]`. Solo cuando la **Dra. Marijose Guerrero Gallo** (responsable sanitaria) lo aprueba se cambia a:
  - `estado: aprobado`
  - `revisado_por: Dra. Marijose Guerrero Gallo, cédula 13034176`
- **Publicación.** `python3 scripts/build_blog.py` publica solo los artículos `aprobado` con `fecha` igual o anterior a hoy (hora de CDMX) en `blog/`, y actualiza `sitemap.xml` y el bloque de blog de `llms.txt`. Un borrador **nunca** entra a `blog/`, al sitemap, a la navegación ni a `llms.txt`. Como el sitio es estático, cada artículo aparece cuando se corre el script y se despliega en su fecha (o después).
- **Validación.** `python3 scripts/build_blog.py --check` revisa frontmatter, mínimo 3 fuentes con URL, nombres de medicamentos prohibidos y palabras de promesa. Para la revisión de la doctora: `python3 scripts/build_blog.py --preview <carpeta fuera del repo>` genera todas las vistas previas con aviso de borrador y `noindex`.
- **Plantilla.** La plantilla añade sola la leyenda «Información educativa. No sustituye la consulta médica.» y la línea de revisión; no se escriben en el `.md`.
- **Cumplimiento (LGS art. 306 y 310, Reglamento de Publicidad):** nunca nombrar medicamentos con receta, principios activos ni marcas; decir «tratamiento con receta, previa evaluación médica»; sin promesas, sin «cura», sin antes y después, sin testimonios, sin porcentajes de éxito de tratamientos; el suplemento no se relaciona con tratar ni prevenir la caída (no se recomienda en el blog). Síntomas urgentes: siempre mandar a atención presencial. CTA suave a `/quiz.html` («haz tu evaluación médica en línea») o `/faq.html`.
- **Fuentes.** Cada dato del artículo se rastrea a una fuente abierta al escribirlo (OMS, IMSS, Secretaría de Salud/gob.mx, DOF, COFEPRIS, AAD, NIH/MedlinePlus, revisiones en PMC). Citas con marcadores [n] en el orden de `fuentes:`.

Estados: **Escrito (borrador)** = archivo en `content/blog/`, espera revisión médica. **Planificado** = solo en esta parrilla; se escribe la semana anterior a su fecha.

Categorías (`categoria`): `cabello` · `habitos` · `telemedicina` · `mitos`.

## 1. Calendario (8 dic 2026 → 14 ene 2027)

| Fecha | Día | Cluster | Estado | Slug | Keyword |
|---|---|---|---|---|---|
| 2026-12-08 | mar | cabello | Escrito (borrador) | caida-de-cabello-en-hombres-que-es-normal | caída de cabello en hombres |
| 2026-12-10 | jue | telemedicina | Escrito (borrador) | receta-medica-en-linea-mexico-es-legal | receta médica en línea México |
| 2026-12-15 | mar | mitos | Escrito (borrador) | mitos-de-la-calvicie | mitos sobre la caída del cabello |
| 2026-12-17 | jue | habitos | Planificado | cuantas-horas-debe-dormir-un-hombre | cuántas horas debe dormir un hombre |
| 2026-12-22 | mar | cabello | Planificado | entradas-en-el-cabello-me-estoy-quedando-calvo | entradas en el cabello hombres |
| 2026-12-24 | jue | habitos | Planificado | alcohol-en-las-fiestas-salud-del-hombre | alcohol y salud |
| 2026-12-29 | mar | telemedicina | Planificado | como-verificar-la-cedula-profesional-de-un-medico | cómo saber si un médico tiene cédula profesional |
| 2026-12-31 | jue | mitos | Planificado | la-calvicie-se-hereda-de-la-madre | la calvicie se hereda de la madre o del padre |
| 2027-01-05 | mar | habitos | Planificado | chequeo-medico-para-hombres-por-edad | chequeo médico para hombres |
| 2027-01-07 | jue | cabello | Planificado | caida-de-cabello-por-estres-efluvio-telogeno | caída de cabello por estrés |
| 2027-01-12 | mar | telemedicina | Planificado | privacidad-de-tus-datos-de-salud-en-linea | datos personales de salud |
| 2027-01-14 | jue | mitos | Planificado | la-creatina-causa-caida-de-cabello | la creatina causa caída del cabello |

Notas de calendario: 24 y 31 dic son vísperas de festivo con poco tráfico; se publican igual (contenido evergreen que se indexa con el tiempo) y el de alcohol es estacional a propósito. Si la revisión médica se atrasa, se recorre la fecha del artículo, nunca se publica sin aprobar.

## 2. Fichas por artículo

Formato: **Fecha · Título** · KW principal · Secundarias · Intención · Enlaces internos · CTA · Fuentes previstas.

### 2.1 Caída de cabello (`cabello`)

- **2026-12-08 · Caída de cabello en hombres: qué es normal y cuándo consultar.** KW: «caída de cabello en hombres». Sec.: cuánto cabello es normal perder al día; por qué se me cae el cabello hombre; alopecia androgenética; caída de cabello por estrés; cómo saber si me estoy quedando calvo. Intención: informacional. Enlaces: /quiz.html, /faq.html; cuando se publiquen, enlazar a mitos-de-la-calvicie, entradas-en-el-cabello-me-estoy-quedando-calvo y caida-de-cabello-por-estres-efluvio-telogeno. CTA: evaluación médica en línea. Fuentes (usadas): AAD shedding y 18 causes; MedlinePlus Genetics; MedlinePlus en español «Caída del cabello»; Ntshingila et al., JAAD Int 2023. **Escrito, ~1,090 palabras.**
- **2026-12-22 · Entradas en el cabello: cómo saber si te estás quedando calvo.** KW: «entradas en el cabello hombres». Sec.: cómo saber si me estoy quedando calvo; me estoy quedando calvo de la coronilla; entradas a los 20 años; me estoy quedando calvo qué hago. Intención: informacional con cola comercial. Enlaces: caída en hombres (pilar), mitos, /quiz.html. CTA: evaluación médica en línea. Fuentes previstas: MedlinePlus Genetics (patrón «M», coronilla, inicio en la adolescencia); AAD 18 causes; AAD «Hair loss: Diagnosis and treatment»; Ntshingila 2023 (miniaturización, escala de Norwood-Hamilton descrita sin imágenes de antes y después). Ojo: no ofrecer autodiagnóstico; describir señales y mandar a evaluación.
- **2027-01-07 · Caída de cabello por estrés: qué es el efluvio telógeno y cuánto dura.** KW: «caída de cabello por estrés». Sec.: el estrés provoca caída del cabello; alopecia por estrés; caída de cabello en hombres por estrés; cuánto dura la caída por estrés. Intención: informacional. Enlaces: caída en hombres, mitos (mito 7), sueño (hábitos), /faq.html. CTA: evaluación si la caída no mejora en unos meses. Fuentes previstas: AAD shedding (detonantes, 6–9 meses); AAD 18 causes (estrés, enfermedad, medicamentos); MedlinePlus en español; IMSS o gob.mx sobre manejo del estrés (salud mental).

### 2.2 Hábitos de salud masculina (`habitos`)

- **2026-12-17 · ¿Cuántas horas debe dormir un hombre? Lo que dice la evidencia por edad.** KW: «cuántas horas debe dormir un hombre». Sec.: dormir 6 horas es suficiente; cuántas horas debe dormir un hombre de 30/40 años; falta de sueño y testosterona; ronquidos fuertes en hombres. Intención: informacional. Enlaces: estrés y caída, chequeo médico, /faq.html. CTA: suave a /faq.html; ronquidos con pausas al respirar → médico presencial (posible apnea). Fuentes previstas: CDC/NIH (NHLBI) recomendaciones de horas por edad; MedlinePlus «Sueño saludable»; IMSS «higiene del sueño»; revisión en PMC sobre sueño y hormonas en hombres (sin promesas).
- **2026-12-24 · Alcohol en las fiestas: qué le hace a tu cuerpo y cómo bajarle sin dejar de convivir.** KW: «alcohol y salud». Sec.: alcohol y salud cardiovascular; alcohol y salud mental; cuánto alcohol tiene la cerveza / el tequila; resaca y sueño. Intención: informacional, estacional. Enlaces: sueño, chequeo médico. CTA: /faq.html. Fuentes previstas: OMS hoja informativa «Alcohol» (no existe nivel seguro); Secretaría de Salud / CONASAMA (línea de ayuda); NIAAA «bebida estándar»; IMSS. Ojo: nada de «una copa al día es buena»; incluir señales de intoxicación grave → 911.
- **2027-01-05 · Chequeo médico para hombres: qué estudios hacerte según tu edad.** KW: «chequeo médico para hombres». Sec.: exámenes médicos para hombres de 40/50 años; chequeo de próstata edad; chequeo médico general para hombres; salud sexual masculina (como parte del chequeo). Intención: informacional, año nuevo. Enlaces: sueño, alcohol, receta en línea (qué sí y qué no se puede hacer a distancia). CTA: /faq.html; recalcar que los chequeos son presenciales (IMSS PrevenIMSS, centros de salud). Fuentes previstas: IMSS PrevenIMSS «Guía para el cuidado de la salud, hombres 20–59»; Secretaría de Salud (presión, glucosa, colesterol); USPSTF; MedlinePlus «Exámenes de salud para hombres». Salud sexual solo como bienestar y motivo de consulta, sin tratamientos.

### 2.3 Telemedicina y receta en línea (`telemedicina`)

- **2026-12-10 · Receta médica en línea en México: cómo funciona y qué dice la ley.** KW: «receta médica en línea México». Sec.: consulta médica en línea es legal; telemedicina en México marco legal; receta médica electrónica México; cómo saber si un médico tiene cédula profesional; comprar medicamentos en línea. Intención: informacional / comercial (confianza). Enlaces: /quiz.html, /faq.html; luego cédula y privacidad. CTA: evaluación médica en línea. Fuentes (usadas): DOF 15-01-2026 LGS Cap. VI Bis «Salud Digital»; CENETEC «Cédula de instrumentos jurídicos de la telesalud» (RIS arts. 28–30, Reglamento de atención médica arts. 64–65); NOM-004-SSA3-2012; NOM-024-SSA3-2012; LFPDPPP 2025; COFEPRIS Ciencia Cofepris No. 9 y alerta del 6 may 2026; OMS falsificados; SEP Registro Nacional de Profesionistas. **Escrito, ~1,240 palabras.**
- **2026-12-29 · Cómo verificar la cédula profesional de un médico (y de una farmacia en línea).** KW: «cómo saber si un médico tiene cédula profesional». Sec.: verificar cédula profesional médica; verificar cédula de doctor; cómo saber si un médico es especialista; comprar medicamentos en línea seguro; farmacia en línea México. Intención: informacional / navegacional. Enlaces: receta en línea, /faq.html (médicos de AKAN). CTA: /faq.html y evaluación. Fuentes previstas: SEP cedulaprofesional.sep.gob.mx (pasos reales del buscador, verificar en pantalla); CONACEM / consejos de especialidad (certificación); COFEPRIS (licencia sanitaria, aviso de funcionamiento, recomendaciones para compras en línea); Reglamento de atención médica art. 65 (registro de especialidad en receta).
- **2027-01-12 · Tus datos de salud en internet: qué protege la ley y qué debes revisar antes de dar clic.** KW: «datos personales de salud». Sec.: aviso de privacidad de datos personales; ley de protección de datos personales salud; derechos ARCO; datos sensibles. Intención: informacional (confianza). Enlaces: receta en línea, /legal.html (aviso de privacidad de AKAN), /faq.html. CTA: /faq.html. Fuentes previstas: LFPDPPP 2025 (arts. 2 y 3 definiciones, 7–8 consentimiento, 15 aviso, derechos ARCO); NOM-004 (confidencialidad del expediente); NOM-024 (seguridad en sistemas electrónicos); LGS art. 71 Septies; Secretaría Anticorrupción y Buen Gobierno (autoridad).

### 2.4 Mitos (`mitos`)

- **2026-12-15 · 8 mitos sobre la caída del cabello en hombres (y lo que sí dice la evidencia).** KW: «mitos sobre la caída del cabello». Sec.: usar gorra provoca calvicie; la calvicie se hereda de la madre; lavarse el cabello diario hace que se caiga; la masturbación causa calvicie; raparse hace que crezca más grueso; la testosterona causa calvicie. Intención: informacional. Enlaces: caída en hombres (pilar), /quiz.html, /faq.html. CTA: evaluación médica en línea. Fuentes (usadas): Merck Manual, pódcast de la Dra. Wendy Levinbook (2022); AAD hairstyles, healthy hair tips, 18 causes, shedding; MedlinePlus Genetics; Lolli et al., Endocrine 2017; Ntshingila et al., JAAD Int 2023; DiMarco y McMichael, J Drugs Dermatol 2017; MedlinePlus en español. **Escrito, ~1,070 palabras.**
- **2026-12-31 · ¿La calvicie se hereda de la madre o del padre? Lo que sabe la genética.** KW: «la calvicie se hereda de la madre o del padre». Sec.: la calvicie se hereda del abuelo materno; la calvicie es hereditaria; la calvicie tiene cura (responder sin prometer y sin «cura»); gen de la calvicie cromosoma X. Intención: informacional. Enlaces: mitos, caída en hombres, entradas. CTA: evaluación médica en línea. Fuentes previstas: MedlinePlus Genetics (gen AR, patrón de herencia «no claro»); Lolli 2017 (loci X y 20p11, poligénica, riesgo con padre calvo y por línea materna); Ntshingila 2023 (~80 % hereditario); Hagenaars et al., PLoS Genet 2017 o estudios del UK Biobank en PMC (cientos de variantes); pódcast Merck.
- **2027-01-14 · ¿La creatina causa caída de cabello? Lo que dicen los estudios.** KW: «la creatina causa caída del cabello». Sec.: creatina y calvicie; creatina y DHT; suplementos del gym y caída de cabello. Intención: informacional (público del gym). Enlaces: mitos, caída en hombres, sueño. CTA: evaluación si ya hay caída con patrón. Fuentes previstas: van der Merwe et al., Clin J Sport Med 2009 (estudio original, pequeño, DHT); revisión sistemática sobre creatina y DHT/caída en PMC (2024–2025); MedlinePlus «Creatina»; ISSN position stand. Ojo: no recomendar ni desaconsejar productos, ni mencionar el suplemento de AKAN.

## 3. Pendientes antes de publicar

1. Revisión médica de los 3 borradores (vista previa con `--preview`).
2. Dar de alta el sitio en Google Search Console y, a las 4–6 semanas, sustituir las bandas de volumen estimadas de `docs/keywords-mx.md` por datos reales.
3. Al publicar cada artículo nuevo, actualizar los enlaces internos de los anteriores que lo mencionan como «cuando se publique».
