# Mapa de plantilla — Axxon 2025 (`assets/axxon-2025-template.pptx`)

Referencia para armar el Kickoff Brief. Usar `python scripts/thumbnail.py` sobre este archivo
si hace falta re-confirmar visualmente antes de duplicar — la plantilla tiene 144 slides, este
mapa cubre solo los que corresponden a este documento.

## Marca — Axxon 2025 (extraído del theme, no inventar valores)

| Uso | Valor |
|---|---|
| Título (major font) | Bebas Neue |
| Cuerpo (minor font) | Segoe UI |
| Fondo claro | `FFFFFF` |
| Fondo oscuro (portada/cierre) | `002060` |
| Texto sobre fondo claro | `0C0C0C` |
| Gris secundario | `E8E8E8` |
| Accent1 (primario) | `000FC4` |
| Accent2 | `702ADD` |
| Accent3 | `E30082` |
| Accent4 | `F06D26` |
| Accent5 | `1074AD` |
| Accent6 | `177E44` |

No usar colores fuera de esta paleta. No usar `#` ni 8 dígitos en pptxgenjs si se genera algo
adicional a mano — al editar XML de la plantilla (que es el método acá, ver abajo) los colores
ya vienen correctos, no hay que reescribirlos salvo que se pida un acento puntual.

## Mapa de secciones → slide de la plantilla a duplicar

| Sección del Kickoff Brief | Slide fuente | Notas |
|---|---|---|
| Portada | `slide3.xml` | Título + subtítulo + "PRESENTACIÓN CORPORATIVA" → reemplazar por "KICKOFF BRIEF" + nombre del proyecto + fecha. Depende de `media1.mp4` (video de fondo) vía `slideLayout2` — **no tocar esa relación**, se degrada la portada si se rompe. |
| Agenda / índice (opcional) | `slide7.xml` | Usar solo si el documento es largo y conviene un índice — para 7-8 slides no hace falta. |
| 1. Objetivo | `slide5.xml` o `slide6.xml` (Resumen ejecutivo) | Un párrafo, no bullets — el objetivo es una frase de impacto, no una lista. |
| 2. Alcance | `slide63.xml` (Tabla comparación) adaptada, o `slide21.xml` (Custom Layout_8, 3 columnas) | Si se necesita in/out of scope como dos bloques, usar 2 columnas de `slide19.xml`/`slide20.xml` en vez de la tabla de comparación (esa es para features vs. planes, no calza semánticamente). |
| 3. Estrategia de Implementación | `slide87.xml` (Gráfico roadmap, estilo Gantt) | Reemplazar los "Item N" por los sprints/hitos reales. Si no hace falta el detalle de Gantt, `slide34.xml`-`slide36.xml` (Línea de tiempo) son una alternativa más simple. |
| 4. Roles y responsabilidades | `slide92.xml`–`slide96.xml` (organigrama) si el equipo tiene jerarquía clara; si es una lista plana, `slide46.xml`–`slide53.xml` (layout "team", nombre+rol) es más simple y evita inventar una jerarquía que no existe. | **Elegir según el caso real** — no forzar un organigrama si el equipo del proyecto no tiene esa estructura. |
| 5. Backlog inicial mapeado al BPC | `slide60.xml` (Tabla reporte, con columnas de peso/valor) o `slide54.xml`–`slide59.xml` (Table Design, elegir el color de acento que no se repita con otra slide del mismo deck) | Columnas: Proceso BPC, Enfoque, Peso (puntos). Si son más de ~8 filas, partir en dos slides en vez de achicar la fuente. |
| Handoff / checklist de cierre | `slide88.xml` o `slide89.xml` (Gráfico to do list) | Encaja bien con el checklist de "Handoff a Fase 1" — ya trae formato de lista con barras de progreso, usar checkmarks en vez de porcentaje si no aplica cuantificar. |
| Cierre | `slide143.xml` ("gracias") | Última slide, sin contenido adicional. |

## Reglas al duplicar y editar

- Duplicar con `scripts/add_slide.py`, nunca copiar el XML a mano (ver SKILL.md del skill `pptx`).
- Hacer **todo** el trabajo estructural (duplicar todas las slides necesarias, borrar las que
  no se usan del rango de ejemplo) antes de editar contenido de ninguna — si se edita primero
  y se duplica después, se clona el contenido ya editado.
- Si el template trae más columnas/ítems de ejemplo que datos reales (ej. la organigrama trae
  6 puestos y el equipo real tiene 4), borrar el grupo completo (imagen + textos) de los
  puestos sobrantes — no dejar cajas de texto vacías.
- Verificar con `markitdown` al final que no quede texto de placeholder ("Item 1", "Nombre y
  Apellido", "Aquí va el texto...") sin reemplazar.
- Correr `scripts/office/validate.py output.pptx --original assets/axxon-2025-template.pptx`
  — el `--original` es obligatorio acá porque la plantilla es grande y puede tener sus propias
  advertencias de schema que no hay que confundir con errores propios.
