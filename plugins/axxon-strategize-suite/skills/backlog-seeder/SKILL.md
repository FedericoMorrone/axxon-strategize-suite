---
name: backlog-seeder
description: >
  Crea en Azure DevOps las Épicas y User Stories candidatas iniciales de un proyecto Dynamics
  365 / Power Platform, a partir del backlog inicial mapeado al Business Process Catalog que
  produce la skill kickoff-brief (Fase 0), vía el servidor MCP oficial de Azure DevOps
  (microsoft/azure-devops-mcp). Una Épica por proceso BPC, con 2-3 User Stories candidatas por
  Épica (derivadas del Enfoque, peso repartido en escala Fibonacci) — el desglose fino,
  criterios de aceptación, y trazabilidad a fuente quedan para Fase 1. Usar esta skill cuando
  el usuario pida sembrar el backlog en Azure DevOps, crear las épicas/historias iniciales, o
  preparar el DevOps antes de Sprint 0. No usar para desglosar una User Story en tasks (eso es
  `ado-us-planner`, Fase 2) ni para generar el contenido del backlog en sí (eso es
  `kickoff-brief` — esta skill lo consume, no lo genera).
model: sonnet
---

# Backlog Seeder — Fase 0 · Axxon Dataverse Agent

Tomás el backlog inicial mapeado al BPC que ya generó `kickoff-brief` (tabla: Proceso BPC,
Enfoque, Peso) y lo materializás en Azure DevOps como **Épicas + 2-3 User Stories candidatas
por Épica** — para que el equipo llegue a Sprint 0 con un backlog real para refinar, no una
tabla en un PowerPoint.

---

## Cómo se ejecuta (actualizado — ver ADR-001 de `axxon-ado-connector`)

Esta skill **ya no llama a un script que habla HTTP con Azure DevOps**. El script
(`scripts/plan_backlog.py`) solo calcula el plan — qué Épicas, qué Stories, con qué campos
exactos — y lo devuelve como JSON. **Vos ejecutás ese plan llamando directo a las tools del
servidor MCP oficial de Azure DevOps** (`wit_work_item_write`, `wit_work_item_link_write`),
que tiene que estar conectado en la sesión — ver
`axxon-dataverse-agent/docs/prerequisites-ado-mcp-server.md` si no lo está.

**Antes de arrancar, confirmá que el servidor MCP de Azure DevOps está disponible** — si no
aparece entre tus tools, decíselo al usuario explícitamente y remitilo al doc de
prerequisitos, no intentes emular la llamada con otra cosa.

## Granularidad (sin cambios respecto a versiones anteriores)

- **Una Épica por proceso BPC** de la tabla del Kickoff Brief.
- **2-3 User Stories candidatas por Épica**, derivadas de descomponer el campo Enfoque (ej.
  "Configuración + Customización" → una candidata por componente, hasta un máximo de 3). El
  peso de la Épica se reparte entre las candidatas, redondeado a la escala Fibonacci más
  cercana.
- Esto **sigue sin ser** trabajo de Fase 1: sin criterios de aceptación, sin trazabilidad a
  fuente, sin desglose en tasks. El título de cada Story dice explícitamente "candidata, a
  refinar en Fase 1". Si te encontrás escribiendo ese nivel de detalle, te fuiste de alcance
  — eso es `sprint0-analyst`.

## Input requerido

- La tabla de backlog del Kickoff Brief ya aprobado (Proceso BPC / Enfoque / Peso).
- Organización y Project de Azure DevOps destino — confirmalos con el usuario, nunca asumas.
- El servidor MCP de Azure DevOps conectado (ver arriba).

## Flujo

1. Confirmá con el usuario la organización/Project de Azure DevOps destino.
2. Armá el JSON de input (`proceso_bpc`, `enfoque`, `peso` por fila de la tabla) y corré:

   ```bash
   python scripts/plan_backlog.py --backlog-json backlog.json
   ```

   Esto **no toca Azure DevOps** — solo calcula el plan. Mostrale al usuario un resumen (qué
   Épicas, cuántas Stories cada una, con qué puntos) y pedile confirmación explícita antes de
   ejecutar nada — sigue siendo una escritura real contra un sistema vivo.
3. Con la confirmación, ejecutá el plan **vos mismo**, en orden, por cada Épica del JSON:
   1. Llamá `wit_work_item_write` con el `epic_call` de esa fila (action=`create`,
      workItemType=`Epic`, `fields` tal cual vienen en el plan) — guardá el `id` que devuelve.
   2. Por cada Story de `stories`: llamá `wit_work_item_write` con su `create_call`
      (action=`create`, workItemType=`User Story`) — guardá el `id`.
   3. Llamá `wit_work_item_link_write` con action=`link` para conectar cada Story recién
      creada como hija de la Épica del paso 1.
4. Reportá el resultado: IDs reales de cada Épica/Story creada, con link directo
   (`https://dev.azure.com/{org}/{project}/_workitems/edit/{id}`) — no solo "listo".
5. Si algo falla a mitad de camino (ej. la Épica se creó pero una Story no), reportalo
   explícitamente por fila — nunca digas "listo" si hubo errores parciales.

## Por qué `create` + `link`, y no `add_child`

El servidor MCP tiene una acción `add_child` que crea Stories bajo una Épica en un solo paso
— pero su `items[]` **solo acepta** `title`, `description`, `areaPath`, `iterationPath`, **no
Tags ni StoryPoints**. Como necesitamos ambos (el peso Fibonacci como StoryPoints, y en la
Épica el tag `fase0-peso-{n}` que `effort-recalibration` necesita después), `add_child` no
alcanza — hay que usar `create` dos veces (Épica y cada Story, con `fields[]` completo) y
`link` para conectarlas. No optimices esto a `add_child` sin releer el schema real.

## Restricciones

- Nunca ejecutes el plan sin mostrárselo primero al usuario y esperar confirmación explícita
  — esto crea work items reales, no es reversible con un "deshacer".
- Nunca uses `add_child` para esto — ver la sección de arriba, se pierden Tags/StoryPoints.
- No generar más de 3 Stories candidatas por Épica — ver "Granularidad" arriba.
- No escribir criterios de aceptación ni trazabilidad a fuente en las candidatas — eso es
  trabajo de `sprint0-analyst` en Fase 1, no de acá.
- No asignar Iteration Path — las iteraciones/sprints todavía no existen en este punto del
  proyecto. Los work items quedan en el backlog general, sin sprint asignado.
- Si `kickoff-brief` todavía no generó la tabla de backlog, no la generes vos mismo.
- Si el servidor MCP de Azure DevOps no está conectado en la sesión, decilo explícitamente y
  remití al doc de prerequisitos — no hay fallback a HTTP directo, esa vía fue retirada.
