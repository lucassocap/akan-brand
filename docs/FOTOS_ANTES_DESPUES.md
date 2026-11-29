# Fotos: antes y después (renders IA → fotos reales de Unsplash)

PR #18, aprobado por Lucas el 2026-11-29 («te doy permiso para cambiar las fotos»).
Licencia y autores: `assets/photography/unsplash/CREDITOS.md`. Los renders de producto con la
marca AKAN se quedan (ninguna foto de stock puede mostrar el empaque real).

| Página · lugar | Antes (render IA) | Después |
|---|---|---|
| index · hero, slide 2 | `premium/hombre_confianza.jpg` | `unsplash/hero-hombre-reforma.webp` (sin rostro completo) |
| index · hero, slide 3 | `premium/pareja_manana.jpg` | `unsplash/hero-manos-pareja.webp` |
| index · tarjeta Desempeño | `premium/hombre_confianza.jpg` | `unsplash/desempeno-manos-almohada.webp` |
| index · sección Desempeño (2 fotos) | `premium/pareja_manana.jpg`, `premium/hombre_confianza.jpg` | `unsplash/desempeno-manos-almohada.webp`, `unsplash/desempeno-cama-luz.webp` |
| index · bento «Caja neutra» | `premium/unboxing_neutral.jpg` | `unsplash/caja-kraft-discreta.webp` |
| index · bento ritual | `photography/lifestyle_v2/grooming_mirror_fresa.jpg` | `unsplash/ritual-manos-crema.webp` |
| index · «Tu equipo médico» (2) | `photography/medical/doctora_01.jpg`, `doctor_02.jpg` | ilustraciones `illustrations/medicos-cedula.webp`, `medicos-telemedicina.webp` |
| index · parallax | `premium/rooftop_morning.jpg` | `unsplash/cdmx-condesa-skyline.webp` |
| tienda · consulta Desempeño | `premium/hombre_confianza.jpg` | `unsplash/desempeno-manos-almohada.webp` |
| brand · fotografía (5) | `hero_v2/hero_polanco_portrait.jpg`, `premium/rooftop_morning.jpg`, `lifestyle_v2/grooming_mirror_fresa.jpg`, `hero_v2/hero_coffee_roma.jpg`, `lifestyle_v2/pareja_polanco.jpg` | `unsplash/lifestyle-reforma-angel.webp`, `cdmx-condesa-skyline.webp`, `ritual-manos-crema.webp`, `lifestyle-descanso.webp`, `pareja-lifestyle.webp` |

## Revisión 2026-11-29 (antes de publicar)

- Quitadas `medica-estetoscopio.webp` y `medico-bata.webp`: el manual dice «sin batas, sin hospitales»
  y una foto de stock bajo «Médicos de verdad. Con cédula vigente.» insinúa que son nuestros médicos
  (publicidad engañosa en salud). En su lugar, las ilustraciones oficiales de escudo y telemedicina;
  la etiqueta «Imagen ilustrativa» pasó a «Seguimiento incluido».
- Recomprimidas `hero-hombre-reforma.webp` (483 → 148 KB, 1400 px) y `cdmx-condesa-skyline.webp`
  (454 → 155 KB, 1800 px). El LCP del hero sigue siendo `premium/hero_light_products.jpg` (61 KB, fetchpriority high).
- Revisado contra reglas de salud: sin pacientes, sin antes/después, sin resultados médicos, sin empaques
  de medicamento; en secciones de condición solo manos/ambiente, sin rostro identificable.

## 2026-11-29 (tarde): personas mexicanas reales

Lucas (dictado): fotos «como las de Cool Credit», de Unsplash, con mexicanos reales: la mayoría güeros y
algunos de rasgos mestizos. Mismo diseño; solo cambian archivos, `src`/`alt` y créditos.
Hoja de contacto: `~/Projects/akan-itza-contenido/fotos-2026-11-29/akan-propuesta.jpg`.

| Página · lugar | Antes (mañana) | Después |
|---|---|---|
| index · hero, slide 2 | `unsplash/hero-hombre-reforma.webp` (sin rostro completo) | `unsplash/hero-hombre-parque.webp` (Víctor G. G. Quiroga, Roma Norte) |
| index · hero, slide 3 | `unsplash/hero-manos-pareja.webp` | `unsplash/hero-pareja.webp` (Alan Quirvan) |
| brand · fotografía · Lifestyle | `unsplash/lifestyle-reforma-angel.webp` | `unsplash/lifestyle-cdmx.webp` (Evan Wise, CDMX) |
| brand · fotografía · Descanso | `unsplash/lifestyle-descanso.webp` | `unsplash/lifestyle-parque-mty.webp` (Cande Westh, Nuevo León) |
| brand · fotografía · Pareja | `unsplash/pareja-lifestyle.webp` | `unsplash/pareja-calle.webp` (Alan Quirvan) |

Sin cambio, a propósito: Desempeño (tarjeta, sección y tienda) y la tarjeta de Caída de cabello siguen sin
rostro (regla de salud); la caja kraft, el ritual de manos y el skyline de la Condesa no llevan personas.
Alternativas que no se usaron (en la hoja): `iSzbNH1HRms` (carlos aranda, Condesa) y `ndue2VxynZQ`
(Salvador Escalante, Monterrey).
