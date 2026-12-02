---
name: backlog-seeder
description: >-
  Siembra las Épicas y requerimientos candidatos de Fase 0 a partir del backlog del Kickoff
  Brief: en Azure DevOps vía el MCP oficial, o en el backlog local si todavía no hay ADO.
model: sonnet
---

# Backlog Seeder — Fase 0 · Axxon Dataverse Agent

Tomás el backlog inicial mapeado al BPC que ya generó `kickoff-brief` (tabla: Proceso BPC,
Enfoque, Peso) y lo materializás como **Épicas + 2-3 User Stories candidatas por Épica** —
para que el equipo llegue a Sprint 0 con un backlog real para refinar, no una tabla en un
PowerPoint. Va a Azure DevOps si el ADO del proyecto está disponible; si no, al **backlog
local** del proyecto (`.d365-backlog/`, contrato ADO §10), que se publica después.

---

## Antes de nada: la fuente del backlog

La decide el script, no vos a ojo (regla del contrato ADO §10, `../../references/ado-contract.md`):

```bash
python scripts/plan_backlog.py --fuente --mcp si|no [--organizacion ORG --project PROY]
```

- `--mcp si` si las tools del servidor MCP de Azure DevOps están entre tus tools; si no, `no`.
- Organización y Project: los que te dé el usuario; si no los da, el script los toma de
  `## Azure DevOps` de `.d365-project.md` (en Fase 0 puede tener solo esas dos líneas).
- Devuelve `{"fuente": "ado" | "local", "motivo": ...}`. **Decile siempre al usuario en qué
  fuente vas a trabajar y por qué.** Si el MCP no responde y por eso quedás en local, decilo
  así y registralo en el log de fase. Nunca cambies de fuente en silencio.
- Con fuente `ado`, si además trae `pendientes_locales` > 0, hay un backlog local sin publicar:
  **ofrecé `backlog-publisher`** (plugin axxon-sprint0-suite; si no está instalado, decí que
  hay que instalarlo) antes de seguir, y **no escribas en ADO por tu cuenta lo que está en el
  backlog local**.

---

## Fuente local: el backlog local

Sin ADO, el plan se guarda en el backlog local en vez de ejecutarse:

```bash
python scripts/plan_backlog.py --backlog-json backlog.json --local --nombre-proyecto "{proyecto}" [--process agile]
```

- Agrega una Épica por proceso BPC (con su peso de Fase 0) y sus candidatas, valida con
  `backlog_local.py` y regenera la vista `.d365-backlog/backlog.md`. `--process` es opcional
  acá: si se sabe, queda guardado para cuando se publique.
- **No duplica:** una Épica con el mismo proceso BPC que ya está en el backlog local no se
  vuelve a agregar (la salida la lista en `ya_estaban`).
- Mostrale al usuario el resumen (Épicas agregadas, candidatas, dónde quedó la vista). No hace
  falta confirmación previa: no escribe en ningún sistema externo.
- El backlog local no se edita a mano: los cambios se piden al agente. Se publica a ADO con
  `backlog-publisher` cuando el ADO del proyecto esté disponible.

## Fuente ADO: cómo se ejecuta (solo por el servidor MCP oficial)

Esta skill **ya no llama a un script que habla HTTP con Azure DevOps**. El script
(`scripts/plan_backlog.py`) solo calcula el plan — qué Épicas, qué Stories, con qué campos
exactos — y lo devuelve como JSON. **Vos ejecutás ese plan llamando directo a las tools del
servidor MCP oficial de Azure DevOps** (`wit_work_item_write`, `wit_work_item_link_write`),
que tiene que estar conectado en la sesión — ver
`../../references/ado-mcp-setup.md` si no lo está.

Si el MCP no aparece entre tus tools, la fuente es local (ver arriba): decíselo al usuario y,
si quiere trabajar contra ADO, remitilo al doc de prerequisitos. No intentes emular la llamada
con otra cosa.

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
- Con fuente ADO: organización y Project de Azure DevOps destino — confirmalos con el usuario,
  nunca asumas — y el servidor MCP conectado.
- Con fuente local: nada más; la organización y el Project hacen falta recién al publicar.

## Flujo con fuente ADO

1. Confirmá con el usuario la organización/Project de Azure DevOps destino **y su process
   template** (Agile, Scrum, Basic o CMMI — ADO → Project settings → Process; contrato ADO
   §9). No asumas Agile: define el tipo de requerimiento candidato (User Story / Product
   Backlog Item / Issue / Requirement) y el campo de esfuerzo (StoryPoints / Effort / Size).
2. Armá el JSON de input (`proceso_bpc`, `enfoque`, `peso` por fila de la tabla) y corré:

   ```bash
   python scripts/plan_backlog.py --backlog-json backlog.json --process agile
   ```

   (`--process` es obligatorio: `agile`, `scrum`, `basic` o `cmmi`.)

   ⚠️ Si el equipo tiene **oculto el backlog de Épicas** (Team Settings → Backlogs), las
   Épicas se crean igual pero no se ven en el tablero — avisale al usuario.

   Esto **no toca Azure DevOps** — solo calcula el plan. Mostrale al usuario un resumen (qué
   Épicas, cuántas Stories cada una, con qué puntos) y pedile confirmación explícita antes de
   ejecutar nada — sigue siendo una escritura real contra un sistema vivo.
3. Con la confirmación, ejecutá el plan **vos mismo**, en orden, por cada Épica del JSON:
   1. Llamá `wit_work_item_write` con el `epic_call` de esa fila (action=`create`,
      workItemType=`Epic`, `fields` tal cual vienen en el plan) — guardá el `id` que devuelve.
   2. Por cada Story de `stories`: llamá `wit_work_item_write` con su `create_call`
      (action=`create`, con el `workItemType` y el campo de esfuerzo que trae el plan según
      el proceso) — guardá el `id`.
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
- Si el servidor MCP de Azure DevOps no está conectado en la sesión, trabajá sobre el backlog
  local y decilo — no hay fallback a HTTP directo, esa vía fue retirada.
- Nunca escribas en ADO lo que está en el backlog local: eso lo publica `backlog-publisher`,
  con vista previa y sin duplicar.
- Nunca edites `.d365-backlog/backlog.json` a mano ni la vista `.md`: todo pasa por
  `plan_backlog.py` / `backlog_local.py`, que validan.
