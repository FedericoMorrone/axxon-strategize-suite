# Axxon Strategize Suite

Skill de **Fase 0** de Axxon Consulting para proyectos Dynamics 365 / Power Platform.

## Skill

| Skill | Qué hace |
|---|---|
| `kickoff-brief` | Genera el Kickoff Brief — documento de transición Ventas → Operaciones, como PowerPoint con el template de marca Axxon 2025 |

## Alcance de esta fase (importante)

Esta skill **no** cubre preventa (RFP, licenciamiento, estimación comercial) — esas
actividades quedan fuera del alcance de Axxon Dataverse Agent por decisión explícita del
equipo (ver ADR-004 del proyecto `axxon-dataverse-agent`). Fase 0 arranca **después** de que
el cliente ya aprobó la propuesta técnico-comercial — es la transición hacia Sprint 0, no la
construcción de la propuesta en sí.

## Asset incluido

`skills/kickoff-brief/assets/axxon-2025-template.pptx` — el template oficial de marca Axxon
2025 (144 slides, paleta y tipografía extraídas del theme). **Pesa ~79MB** por un video de
fondo embebido en la portada — se dejó intacto para no arriesgar romper el efecto visual de
portada; si el tamaño del repo se vuelve un problema, es un candidato a limpiar más adelante
(ver nota en `references/template-slide-map.md`).

## Origen del contenido

Metodología y estructura del Kickoff Brief definidas en conversación con el arquitecto del
proyecto (no viene de una skill previa existente, a diferencia de Sprint0/Delivery Suite).
