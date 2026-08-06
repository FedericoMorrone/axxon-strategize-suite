# Axxon Strategize Suite

Skills de **Fase 0** de Axxon Consulting para proyectos Dynamics 365 / Power Platform.

## Skills

| Skill | Qué hace |
|---|---|
| `kickoff-brief` | Genera el Kickoff Brief — documento de transición Ventas → Operaciones, como PowerPoint con el template de marca Axxon 2025. Incluye plan de sesiones de refinamiento (propuesta, no reserva real). |
| `backlog-seeder` | Crea en Azure DevOps las Épicas + 2-3 User Stories candidatas por Épica, a partir del backlog del Kickoff Brief (1 Épica por proceso BPC, candidatas derivadas del Enfoque, peso repartido en escala Fibonacci) |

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

## Dependencia externa

`backlog-seeder` requiere el módulo `ado_client.py`, vendorizado desde el repo canónico
**`axxon-ado-connector`** (no referenciado en runtime — copiado). Ver ese repo antes de tocar
`scripts/ado_client.py` acá directamente.

## Origen del contenido

Metodología definida en conversación con el arquitecto del proyecto — no viene de skills
previas existentes, a diferencia de Sprint0/Delivery Suite.
