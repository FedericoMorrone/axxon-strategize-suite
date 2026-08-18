# Axxon Strategize Suite

Skills de **Fase 0** de Axxon Consulting para proyectos Dynamics 365 / Power Platform.

## Skills

| Skill | Qué hace |
|---|---|
| `kickoff-brief` | Genera el Kickoff Brief — documento de transición Ventas → Operaciones, como PowerPoint con el template de marca Axxon 2025. Incluye plan de sesiones de refinamiento (propuesta, no reserva real). |
| `backlog-seeder` | Crea en Azure DevOps las Épicas + 2-3 User Stories candidatas por Épica, a partir del backlog del Kickoff Brief — vía el servidor MCP oficial de Azure DevOps (ya no HTTP directo) |

`backlog-seeder` consume el output de `kickoff-brief` — no genera contenido de backlog por su
cuenta, solo lo materializa en Azure DevOps.

## Alcance de esta fase (importante)

Esta suite **no** cubre preventa (RFP, licenciamiento, estimación comercial) — fuera del
alcance de Axxon Dataverse Agent por decisión explícita (ver ADR-004 del proyecto
`axxon-dataverse-agent`). Fase 0 arranca **después** de que el cliente ya aprobó la propuesta.

## Asset incluido

`skills/kickoff-brief/assets/axxon-2025-template.pptx` — template oficial Axxon 2025, recortado
a los 10 slides necesarios (144 → 10), video de fondo de portada reemplazado por su imagen de
poster estática. ~5.1MB.

## Dependencia externa — actualizado (ADR-001 de `axxon-ado-connector`)

`backlog-seeder` **ya no vendoriza `ado_client.py`** — desde el pivot a usar el servidor MCP
oficial de Azure DevOps (`microsoft/azure-devops-mcp`) como vía estándar, el script
(`scripts/plan_backlog.py`) solo calcula el plan (JSON), sin tocar la red. Quien ejecuta el
plan es Claude, llamando directo a las tools del servidor MCP conectado en la sesión — ver
`axxon-dataverse-agent/docs/prerequisites-ado-mcp-server.md` para instalarlo, y el ADR-001 en
`axxon-ado-connector` para el detalle completo de la decisión y el schema real verificado.

## Origen del contenido

Metodología definida en conversación con el arquitecto del proyecto — no viene de skills
previas existentes, a diferencia de Sprint0/Delivery Suite.
