# Formato de artículo (content/blog/<slug>.md)

```
---
titulo: Caída de cabello en hombres: qué es normal y cuándo consultar
slug: caida-de-cabello-en-hombres-que-es-normal
descripcion: Meta descripción de 120–155 caracteres, con la keyword al inicio y sin promesas.
fecha: 2026-12-08
estado: borrador
categoria: cabello
keyword: caída de cabello en hombres
secundarias: por qué se me cae el pelo; cuánto cabello es normal perder al día; alopecia androgenética
volumen_estimado: 8k–15k/mes MX (estimación)
revisado_por: [pendiente médica]
fuentes:
  - American Academy of Dermatology (AAD). Do you have hair loss or hair shedding? | https://www.aad.org/public/diseases/hair-loss/insider/shedding
  - MedlinePlus Genetics (NIH/NLM). Androgenetic alopecia. 2023. | https://medlineplus.gov/genetics/condition/androgenetic-alopecia/
faq:
  - ¿Cuánto cabello es normal perder al día? | Entre 50 y 100 cabellos al día es normal, según la AAD.
  - ¿Pregunta 2? | Respuesta corta 1–3 frases, el mismo texto que la sección del artículo.
---
Párrafo de entrada (2–3 frases) que responde la pregunta principal directamente (respuesta en las primeras 40–60 palabras).

## ¿Pregunta en forma de H2?

Párrafo. Texto con **negritas** y [enlaces](https://url) y citas tipo [1] que remiten al número de la lista de fuentes (orden de `fuentes:`).

- viñeta
- viñeta

1. paso numerado
2. paso numerado

### Subtítulo H3 opcional
```

Reglas del parser (simple, a propósito): frontmatter `clave: valor` en una línea; listas `fuentes:` y `faq:` con
líneas `  - texto | url` o `  - pregunta | respuesta`. Cuerpo: solo `##`, `###`, párrafos, `- `, `1. `,
`**negrita**`, `*cursiva*`, `[texto](url)`, `> cita`. Sin HTML, sin tablas, sin imágenes. NO pongas H1 (lo pone la
plantilla con `titulo`). NO pongas la leyenda ni la línea del revisor (las pone la plantilla).
Enlaces internos a otras páginas del sitio: rutas absolutas (`/faq.html`, `/blog/<slug>.html`).
