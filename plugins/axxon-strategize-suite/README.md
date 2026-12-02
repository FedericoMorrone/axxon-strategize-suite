# Axxon Strategize Suite

Skills de **Fase 0** de Axxon Consulting para proyectos Dynamics 365 / Power Platform.

## Skills

| Skill | Qué hace |
|---|---|
| `kickoff-brief` | Genera el Kickoff Brief — documento de transición Ventas → Operaciones, como **HTML autocontenido** con la marca Axxon 2025. Incluye plan de sesiones de refinamiento (propuesta, no reserva real). |
| `backlog-seeder` | Crea en Azure DevOps las Épicas + 2-3 User Stories candidatas por Épica, a partir del backlog del Kickoff Brief — vía el servidor MCP oficial de Azure DevOps (ya no HTTP directo) |

`backlog-seeder` consume el output de `kickoff-brief` — no genera contenido de backlog por su
cuenta, solo lo materializa en Azure DevOps.

## Alcance de esta fase (importante)

Esta suite **no** cubre preventa (RFP, licenciamiento, estimación comercial) — fuera del
alcance de Axxon Dataverse Agent por decisión explícita (ver ADR-004 del proyecto
`axxon-dataverse-agent`). Fase 0 arranca **después** de que el cliente ya aprobó la propuesta.

## `kickoff-brief` — migrado de PowerPoint a HTML

El flujo anterior (manipular el template `.pptx` real: unzip → editar XML slide por slide →
rezipear → validar) tomaba ~85 pasos — demasiado pesado para ser el primer documento que ve un
consultor usando el agente. Ahora genera **HTML autocontenido** vía
`scripts/build_kickoff_brief_html.py` — un solo script, sin manipulación de OOXML, con la
misma marca Axxon 2025 (Bebas Neue + Segoe UI, `#000FC4`/`#002060`) que ya usan `fdd-builder`,
`blueprint-builder`, y `effort-recalibration` en `axxon-sprint0-suite`.

## Asset legado (ya no se usa para generar)

`skills/kickoff-brief/assets/axxon-2025-template.pptx` — template oficial Axxon 2025 (144 →
10 slides, ~5.1MB) y `skills/kickoff-brief/references/template-slide-map.md` — quedan como
referencia de diseño (paleta, tipografía), no se usan en la generación actual.

## Dependencia externa — servidor MCP oficial de Azure DevOps

`backlog-seeder` **ya no vendoriza `ado_client.py`** — desde el pivot a usar el servidor MCP
oficial de Azure DevOps (`microsoft/azure-devops-mcp`) como vía estándar, el script
(`scripts/plan_backlog.py`) solo calcula el plan (JSON), sin tocar la red. Quien ejecuta el
plan es Claude, llamando directo a las tools del servidor MCP conectado en la sesión — ver
`references/ado-mcp-setup.md` (incluido en el plugin) para instalarlo.

Sin el ADO del proyecto (o con el MCP sin responder), `backlog-seeder` guarda las Épicas y
candidatas en el **backlog local** del proyecto (`.d365-backlog/backlog.json` + la vista
`backlog.md`, contrato ADO §10) y avisa en qué fuente trabajó. Ese backlog se publica después a ADO
con `backlog-publisher` (axxon-sprint0-suite), sin duplicar.

## Origen del contenido

Metodología definida en conversación con el arquitecto del proyecto — no viene de skills
previas existentes, a diferencia de Sprint0/Delivery Suite.
