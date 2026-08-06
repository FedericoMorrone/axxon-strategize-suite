# Axxon Strategize Suite — Repositorio

Skill de Fase 0 de Axxon Consulting: el **Kickoff Brief**, documento de transición Ventas →
Operaciones para proyectos Dynamics 365 / Power Platform, entregado como PowerPoint con el
template de marca Axxon 2025.

## Instalación

```
/plugin marketplace add <url-de-este-repo>
/plugin install axxon-strategize-suite@axxon-strategize-suite-marketplace
```

## Relación con Axxon Dataverse Agent

El subagente `strategize-analyst` (Fase 0) de `axxon-dataverse-agent` carga la skill
`kickoff-brief` de este plugin. Antes de este release, `strategize-analyst` era un stub
bloqueado (`skills: []`) — a partir de acá queda funcional.
