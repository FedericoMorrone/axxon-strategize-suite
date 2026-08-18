# Changelog — Axxon Strategize Suite

## v0.1.0 (2026-08-06)

Primera versión. Skill `kickoff-brief`, diseñada desde cero en conversación con el arquitecto
(no convertida de contenido preexistente, a diferencia de Sprint0/Delivery Suite).

- 5 secciones definidas: Objetivo, Alcance, Estrategia de Implementación, Roles y
  responsabilidades, Backlog inicial mapeado al BPC (macro, con peso en puntos Fibonacci).
- Entrega siempre como `.pptx` con el template de marca Axxon 2025 (incluido como asset).
- `references/template-slide-map.md` documenta qué slide de la plantilla usar para cada
  sección, la paleta oficial extraída del theme, y las reglas de edición.
- Excluye deliberadamente RFP/licenciamiento/estimación comercial — eso es preventa, fuera del
  alcance de Axxon Dataverse Agent (ver ADR-004).

## v0.1.1 (2026-08-06)

- Recortada la plantilla de 144 a 10 slides (solo las que este documento usa).
- Eliminado definitivamente el video de fondo de la portada/cierre (`media1.mp4`, 75MB) —
  reemplazado por su imagen de poster estática, mismo resultado visual.
- Asset resultante: 79MB → 5.1MB.
- Actualizado `references/template-slide-map.md` con la selección final por sección (ya no
  quedan alternativas a elegir, salvo Roles: organigrama vs. lista plana, según el caso real).

## v0.2.0 (2026-08-06)

- Nueva skill `backlog-seeder`: crea Épicas + 1 User Story placeholder por Épica en Azure
  DevOps, a partir del backlog del Kickoff Brief (1 Épica por proceso BPC, granularidad
  decidida explícitamente — sin desglose fino, eso es Fase 1).
- Vendorizado `ado_client.py` desde el nuevo repo canónico `axxon-ado-connector` — construido
  como consecuencia directa de esta skill (sería la 3ra copia divergente si no se compartía).
- `kickoff-brief` extendida con una 6ta sección: Plan de sesiones de refinamiento (propuesta
  de calendario previo a Sprint 0 — no reserva nada real, no toca ADO ni calendarios).

## v0.3.0 (2026-08-06)

- `backlog-seeder` cambia de granularidad: de 1 Story placeholder genérica por Épica, a **2-3
  Stories candidatas por Épica**, derivadas de descomponer el campo Enfoque (ej.
  "Configuración + Customización" → 2 candidatas). Peso repartido en escala Fibonacci.
- Sigue sin ser trabajo de Fase 1: sin criterios de aceptación, sin trazabilidad a fuente, sin
  desglose en tasks — solo una descomposición más útil que una sola línea genérica.
- Corregido un bug encontrado al testear: el split por "+" rompía enfoques con paréntesis (ej.
  "Configuración (Business Rules + Power Automate)" generaba un componente inválido). Ahora
  el split respeta paréntesis como un bloque atómico.

## v0.4.0 (2026-08-18)

- **`backlog-seeder` migrada al servidor MCP oficial de Azure DevOps** (piloto de ADR-001 en
  `axxon-ado-connector`) — ya no habla HTTP directo vía `ado_client.py`.
- `scripts/seed_backlog.py` reemplazado por `scripts/plan_backlog.py`: mismo cálculo (Fibonacci,
  descomposición de Enfoque), pero ya no toca la red — devuelve un plan JSON con los payloads
  exactos (`fields[]`) para que Claude llame directo a `wit_work_item_write`/
  `wit_work_item_link_write` del servidor MCP.
- `scripts/ado_client.py` eliminado de esta skill — ya no hace falta vendorizarlo acá.
- Documentado el motivo técnico real (verificado contra el código fuente del servidor) de
  usar `create` + `link` en vez de `add_child`: `add_child` no permite setear Tags ni
  StoryPoints al crear.
