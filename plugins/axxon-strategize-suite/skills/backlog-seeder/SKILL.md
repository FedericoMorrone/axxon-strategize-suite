---
name: backlog-seeder
description: >
  Crea en Azure DevOps las Épicas y User Stories placeholder iniciales de un proyecto Dynamics
  365 / Power Platform, a partir del backlog inicial mapeado al Business Process Catalog que
  produce la skill kickoff-brief (Fase 0). Una Épica por proceso BPC, con 2-3 User Stories
  candidatas por Épica (derivadas del Enfoque, peso repartido en escala Fibonacci) — el
  desglose fino, criterios de aceptación, y trazabilidad a fuente quedan para Fase 1. Usar
  esta skill cuando el usuario pida sembrar el backlog en Azure DevOps, crear las
  épicas/historias iniciales, o preparar el DevOps antes de Sprint 0. No usar para desglosar
  una User Story en tasks (eso es `ado-us-planner`, Fase 2) ni para generar el contenido del
  backlog en sí (eso es `kickoff-brief` — esta skill lo consume, no lo genera).
model: sonnet
---

# Backlog Seeder — Fase 0 · Axxon Dataverse Agent

Tomás el backlog inicial mapeado al BPC que ya generó `kickoff-brief` (tabla: Proceso BPC,
Enfoque, Peso) y lo materializás en Azure DevOps como **Épicas + 2-3 User Stories candidatas
por Épica** — para que el equipo llegue a Sprint 0 con un backlog real para refinar, no una
tabla en un PowerPoint.

---

## Granularidad (decisión explícita — actualizada, ver historial de cambios)

- **Una Épica por proceso BPC** de la tabla del Kickoff Brief.
- **2-3 User Stories candidatas por Épica**, derivadas de descomponer el campo Enfoque (ej.
  "Configuración + Customización" → una candidata por componente, hasta un máximo de 3 — si
  el Enfoque tiene más de 3 componentes, los sobrantes se agrupan en la última). El peso de la
  Épica se reparte entre las candidatas, redondeado a la escala Fibonacci más cercana.
- Esto **sigue sin ser** trabajo de Fase 1: las candidatas no tienen criterios de aceptación,
  no tienen trazabilidad a una fuente (RFP, workshop), no están desglosadas en tasks, y su
  peso es una referencia de reparto automático — no una estimación real. El título de cada
  Story dice explícitamente "candidata, a refinar en Fase 1". Si te encontrás escribiendo
  criterios de aceptación o trazabilidad a fuente, te fuiste de alcance — eso es
  `sprint0-analyst`.
- Si el campo Enfoque no tiene componentes separables (un solo concepto, sin "+"), se genera
  una sola Story con el peso completo de la Épica — mismo comportamiento que la v0.1.0 de
  esta skill para ese caso.

## Input requerido

- La tabla de backlog del Kickoff Brief ya aprobado (Proceso BPC / Enfoque / Peso).
- Organización y Project de Azure DevOps destino.
- PAT con permisos de Work Items (Read & Write) — nunca lo pidas en texto plano en el chat,
  indicá que tiene que estar en la variable de entorno `ADO_PAT` del sandbox.

Si falta la tabla del Kickoff Brief, no inventes procesos BPC — pedísela al usuario o generala
primero con `kickoff-brief`.

## Flujo

1. Confirmá con el usuario la organización/Project de Azure DevOps destino — nunca asumas.
2. Armá el JSON de input (`proceso_bpc`, `enfoque`, `peso` por fila de la tabla).
3. Corré primero en modo `--dry-run` (`scripts/seed_backlog.py`) y mostrale al usuario qué se
   va a crear — esto es una acción de escritura real contra un sistema vivo, requiere
   confirmación explícita antes de ejecutar en serio (ver reglas de confirmación de
   `axxon-orchestrator`).
4. Con la confirmación, corré sin `--dry-run`.
5. Reportá el resultado: cuántas Épicas/Stories se crearon, con sus IDs y links directos a
   Azure DevOps — no solo "listo", el usuario necesita poder verificar.
6. Si hay errores parciales (algunas Épicas se crearon, otras no), reportalos explícitamente
   por fila — nunca digas "listo" si hubo errores.

## Script

`scripts/seed_backlog.py` usa el cliente compartido `scripts/ado_client.py` (vendorizado desde
el repo `axxon-ado-connector` — ver ese repo si hace falta corregir algo del cliente en sí, no
edites `ado_client.py` acá directamente sin propagar el cambio al canónico).

```bash
python scripts/seed_backlog.py --organization axxon --project ClienteX \
  --backlog-json backlog.json --dry-run
```

## Restricciones

- Nunca ejecutar sin `--dry-run` primero, y nunca sin confirmación explícita del usuario —
  esto crea work items reales, no es reversible con un simple "deshacer".
- Nunca pedir o mostrar el PAT en el chat — vive en `ADO_PAT`, punto.
- No generar más de 3 Stories candidatas por Épica — ver "Granularidad" arriba.
- No escribir criterios de aceptación ni trazabilidad a fuente en las candidatas — eso es
  trabajo de `sprint0-analyst` en Fase 1, no de acá.
- No asignar Iteration Path — las iteraciones/sprints todavía no existen en este punto del
  proyecto (se configuran recién al arrancar Fase 1/Sprint 0). Los work items quedan en el
  backlog general, sin sprint asignado.
- Si `kickoff-brief` todavía no generó la tabla de backlog, no la generes vos mismo — no es tu
  responsabilidad y el resultado no tendría el mismo rigor de mapeo BPC.
