# Mapa de plantilla — Axxon 2025 (`assets/axxon-2025-template.pptx`)

Referencia para armar el Kickoff Brief. **Esta plantilla ya viene recortada** a los 10 slides
que este documento necesita (de las 144 originales) — no hace falta filtrar entre opciones
irrelevantes. El video de fondo de la portada fue reemplazado por su imagen de poster estática
(mismo look visual, sin el archivo de video de 75MB).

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

## Mapa de secciones → slide de la plantilla (ya incluidos, no hay que elegir entre alternativas)

| Sección del Kickoff Brief | Slide | Notas |
|---|---|---|
| Portada | `slide3.xml` | Título + subtítulo + "PRESENTACIÓN CORPORATIVA" → reemplazar por "KICKOFF BRIEF" + nombre del proyecto + fecha. El fondo es una imagen estática (globo), no video — se puede editar/duplicar sin restricciones especiales. |
| Agenda / índice (opcional) | `slide7.xml` | Usar solo si el documento es largo y conviene un índice — para 7-8 slides no hace falta, se puede omitir. |
| 1. Objetivo | `slide6.xml` (Resumen ejecutivo) | Un párrafo, no bullets — el objetivo es una frase de impacto, no una lista. |
| 2. Alcance | `slide20.xml` (Custom Layout_7, 2 columnas) | Columna izquierda = Incluido, columna derecha = Explícitamente fuera de alcance. |
| 3. Estrategia de Implementación | `slide87.xml` (Gráfico roadmap, estilo Gantt) | Reemplazar los "Item N" por los sprints/hitos reales. |
| 4. Roles y responsabilidades | `slide96.xml` (organigrama) o `slide46.xml` (lista plana "team", nombre+rol) | **Elegir según el caso real**: usar el organigrama si el equipo tiene jerarquía clara, la lista plana si no — no forzar una jerarquía que no existe. `slide46.xml` acepta hasta 5 personas; si el equipo real tiene menos, borrar el grupo completo (línea + nombre + rol) de los sobrantes. |
| 5. Backlog inicial mapeado al BPC | `slide60.xml` (Tabla reporte) | Columnas: Proceso BPC, Enfoque, Peso (puntos). Si son más de ~8 filas, partir en dos slides en vez de achicar la fuente. |
| 6. Plan de sesiones de refinamiento | `slide88.xml` (Gráfico to do list) — **duplicar una segunda vez**, no reusar la misma instancia que el checklist de Handoff | Una fila por sesión propuesta: objetivo, participantes, duración, épicas que cubre. No confundir con el checklist de Handoff — son dos slides distintas aunque compartan layout. |
| Handoff / checklist de cierre | `slide88.xml` (Gráfico to do list) | Encaja con el checklist de "Handoff a Fase 1" — reemplazar el % de cumplimiento por un check/pendiente si no aplica cuantificar. |
| Cierre | `slide143.xml` ("gracias") | Última slide, sin contenido adicional. Fondo estático, mismo caso que la portada. |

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
  — el `--original` es buena práctica igual, por si la plantilla tiene alguna advertencia de
  schema propia que no hay que confundir con un error introducido acá.
