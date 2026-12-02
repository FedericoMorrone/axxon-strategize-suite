# Changelog — Axxon Strategize Suite

## v0.5.0 (2026-08-24)

- **`kickoff-brief` migrada de PowerPoint a HTML.** El flujo anterior (manipular el template
  real: unzip → editar XML slide por slide → rezipear → validar) tomaba ~85 pasos — el
  problema real que motivó el cambio: es el primer documento que ve un consultor nuevo usando
  el agente, y ese primer contacto era el más pesado de todo el ecosistema.
- Nuevo `scripts/build_kickoff_brief_html.py` reemplaza el flujo de plantilla `.pptx` — un
  solo script, sin manipulación de OOXML, misma marca Axxon 2025 (Bebas Neue + Segoe UI,
  `#000FC4`/`#002060`) que ya usan `fdd-builder`/`blueprint-builder`/`effort-recalibration`
  en `axxon-sprint0-suite`.
- Las 6 secciones + handoff se mantienen sin cambios de contenido (Objetivo, Alcance,
  Estrategia, Roles, Backlog BPC con total automático, Plan de refinamiento, Checklist de
  handoff) — solo cambió el formato de salida, no la metodología.
- `assets/axxon-2025-template.pptx` y `references/template-slide-map.md` quedan como
  referencia de diseño (paleta, tipografía) — ya no se usan para generar.
- Probado end-to-end con un caso simulado realista (Customer Service Transformation, 3
  procesos BPC, 2 sesiones de refinamiento) — verificado visualmente antes de pushear.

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

## v0.3.0 (2026-08-06)

- `backlog-seeder` cambia de granularidad: de 1 Story placeholder genérica por Épica, a **2-3
  Stories candidatas por Épica**, derivadas de descomponer el campo Enfoque (ej.
  "Configuración + Customización" → 2 candidatas). Peso repartido en escala Fibonacci.
- Sigue sin ser trabajo de Fase 1: sin criterios de aceptación, sin trazabilidad a fuente, sin
  desglose en tasks — solo una descomposición más útil que una sola línea genérica.
- Corregido un bug encontrado al testear: el split por "+" rompía enfoques con paréntesis (ej.
  "Configuración (Business Rules + Power Automate)" generaba un componente inválido). Ahora
  el split respeta paréntesis como un bloque atómico.

## v0.2.0 (2026-08-06)

- Nueva skill `backlog-seeder`: crea Épicas + 1 User Story placeholder por Épica en Azure
  DevOps, a partir del backlog del Kickoff Brief (1 Épica por proceso BPC, granularidad
  decidida explícitamente — sin desglose fino, eso es Fase 1).
- Vendorizado `ado_client.py` desde el nuevo repo canónico `axxon-ado-connector` — construido
  como consecuencia directa de esta skill (sería la 3ra copia divergente si no se compartía).
- `kickoff-brief` extendida con una 6ta sección: Plan de sesiones de refinamiento (propuesta
  de calendario previo a Sprint 0 — no reserva nada real, no toca ADO ni calendarios).

## v0.1.1 (2026-08-06)

- Recortada la plantilla de 144 a 10 slides (solo las que este documento usa).
- Eliminado definitivamente el video de fondo de la portada/cierre (`media1.mp4`, 75MB) —
  reemplazado por su imagen de poster estática, mismo resultado visual.
- Asset resultante: 79MB → 5.1MB.
- Actualizado `references/template-slide-map.md` con la selección final por sección (ya no
  quedan alternativas a elegir, salvo Roles: organigrama vs. lista plana, según el caso real).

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

## v0.6.0 (2026-11-04)

- **Process template (hallazgo H-10):** se elimina el supuesto Agile (`User Story` +
  `StoryPoints`). Ver contrato ADO §9 (`axxon-dataverse-agent/docs/ado-contract.md`).
  - `plan_backlog.py`: `--process` obligatorio (o `ADO_PROCESS`); el tipo de requerimiento
    candidato y el campo de esfuerzo salen de `process_map.py` (vendorizado).
  - `backlog-seeder`: confirma el proceso antes de planificar; avisa si el backlog de
    Épicas está oculto en el equipo (hallazgo H-14).
- **Descripciones de skills acortadas (hallazgo H-02):** Claude Code carga en cada turno un
  listado de skills con presupuesto de caracteres (~1% del contexto) y, si se excede,
  descarta las descripciones de las skills menos usadas — verificado en la documentación
  oficial y en una sesión real, donde las skills de este paquete aparecían sin descripción
  (afecta la activación automática). Se reescribieron a < 300 caracteres, caso de uso
  principal primero, en bloque YAML `>-`. Total de las 35 skills axxon: 26.540 → ~6.400
  caracteres.

## v0.6.1 (2026-11-30)

- **Referencias empaquetadas (AB#45558).** Lo que se instala de un plugin es solo su carpeta
  `plugins/<plugin>/`: las rutas a `docs/` de la raíz del repo o a ADR de otro repo no existían en
  la máquina del consultor. Ahora las skills apuntan a copias dentro del plugin.
- Nuevo `references/ado-mcp-setup.md` (copia generada; MCP local por stdio con `-a azcli`).
  `backlog-seeder`, `plan_backlog.py` y el README apuntan ahí; se quitaron las citas a
  "ADR-001 de `axxon-ado-connector`" (repo retirado).

## v0.6.2 (2026-12-02)

- `process_map.py`: fuente del tipo y del campo de esfuerzo por proceso verificada con la API de
  procesos de Azure DevOps; Basic → Issue / Effort confirmado (AB#45560).

## v0.6.3 (2026-12-02)

- **Sello de versión en el Kickoff Brief (AB#45582).** El HTML termina con "Generado con
  kickoff-brief · axxon-strategize-suite v{versión} · {fecha}", leído del `plugin.json`.

## v0.6.4 (2026-12-02)

- `backlog-seeder/scripts/backlog_local.py`: copia generada del módulo del backlog local (FEAT-001,
  AB#45961; lo usará T-2).
- Nueva copia del contrato ADO en `references/ado-contract.md` (v1.1, con §10 «Backlog local»): la
  cita `backlog_local.py` y la necesita el seeder.

## v0.6.5 (2026-12-02)

- **`backlog-seeder` trabaja sin ADO (FEAT-001 T-2, AB#45995).** `plan_backlog.py` suma:
  - `--fuente --mcp si|no`: decide la fuente del backlog (ADO solo si hay organización y Project y
    el MCP responde) y, con ADO, informa cuántos ítems del backlog local faltan publicar.
  - `--local`: guarda Épicas (con peso de Fase 0) y candidatas en `.d365-backlog/backlog.json`,
    valida y regenera la vista. No duplica: una Épica con el mismo proceso BPC no se vuelve a agregar.
  - `--pendientes`: lista lo que falta publicar.
  - La vía ADO no cambia (mismo plan de llamadas MCP, `--process` obligatorio).
- `SKILL.md`: la skill dice siempre en qué fuente trabaja; con ADO y backlog local pendiente,
  ofrece `backlog-publisher` y no escribe en ADO lo que está en local.
- Tests en `tests/test_plan_backlog_local.py` (16), fuera del paquete del plugin.
- Correcciones de la revisión (PR 4631): las filas de entrada se validan (sin `proceso_bpc` da un
  error claro, también en la vía ADO); un backlog local ya inválido se informa antes de numerar; un
  `--process` distinto del guardado es error; `--fuente --backlog RUTA` cuenta pendientes en otra ruta.

