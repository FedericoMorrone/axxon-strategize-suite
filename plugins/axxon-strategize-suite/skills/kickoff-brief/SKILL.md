---
name: kickoff-brief
description: >
  Genera el Kickoff Brief — documento de transición de Ventas a Operaciones en un proyecto
  Dynamics 365 / Power Platform de Axxon Consulting, como HTML autocontenido con la marca
  Axxon 2025. Traduce una propuesta técnico-comercial aprobada en: Objetivo, Alcance,
  Estrategia de Implementación, Roles y responsabilidades, backlog inicial mapeado al Business
  Process Catalog con peso en puntos, y sesiones de refinamiento previas a Sprint 0. Usar
  cuando el usuario pida el kickoff brief, el documento de arranque de proyecto, o traducir
  una propuesta aprobada en un brief para el equipo. No usar para RFP/licenciamiento (preventa,
  fuera de este supraagente), análisis detallado de requerimientos (`sprint0-analyst`, Fase 1),
  ni para crear work items en Azure DevOps (`backlog-seeder` — esta skill prepara contenido).
---

# Kickoff Brief — Fase 0 · Axxon Dataverse Agent

Generás el documento que marca la transición formal entre **Ventas** (propuesta ya aprobada
por el cliente) y **Operaciones** (arranque de Sprint 0 / Fase 1 · Plan). No es un documento
de venta — es un documento operativo, para que el equipo de delivery empiece a trabajar sin
tener que releer la propuesta comercial completa.

> **Cambio de formato**: versiones anteriores de esta skill generaban `.pptx`, manipulando el
> template real de Axxon (unzip → editar XML slide por slide → rezipear → validar) — un flujo
> de ~85 pasos, demasiado pesado para ser el primer documento que ve un consultor nuevo usando
> el agente. El output actual siempre es **HTML**, vía `scripts/build_kickoff_brief_html.py` —
> un solo script, sin manipulación de OOXML. El template `.pptx` original
> (`assets/axxon-2025-template.pptx`) y su mapa de slides (`references/template-slide-map.md`)
> quedan como referencia de diseño, ya no se usan para generar.

---

## Principio de granularidad

Este documento trabaja a nivel de **oportunidad/proyecto**, no de requerimiento atómico.
Cualquier cosa que requiera trazabilidad fina (requerimiento → fuente → validación → gap) no
va acá — eso es trabajo de `d365-requirements-analyst` en Fase 1. Si te encontrás escribiendo
el detalle de un campo, una regla de negocio, o un mapeo 1:1 contra un proceso BPC específico,
te fuiste de nivel — subí de vuelta a la vista de propuesta.

## Input requerido

- La propuesta técnico-comercial aprobada (documento, o el resumen que el usuario te pase).
- Fecha de aprobación y nombre del sponsor del lado del cliente.
- Si existe, el RFP original — solo como contexto adicional, no como fuente primaria (la
  fuente primaria es la propuesta *aprobada*, que puede haber cambiado respecto al RFP).

Si falta alguno de estos, pedilo explícitamente antes de generar el documento — no completes
secciones con supuestos no confirmados por el usuario.

---

## Las 6 secciones + handoff (contenido)

### 1. Objetivo

Una frase de impacto (2-3 líneas), no una lista. Qué resuelve el proyecto para el negocio del
cliente, no qué construye técnicamente — eso va en Alcance/Estrategia.

### 2. Alcance

- **Incluido**: módulos/capacidades que sí forman parte del proyecto, a nivel de área
  funcional (no de requerimiento).
- **Explícitamente fuera de alcance**: lo que el cliente pidió o mencionó pero *no* está en la
  propuesta aprobada — esta sub-sección es la que previene scope creep en Sprint 0. Si la
  propuesta no aclara algo que vos sabés que el cliente va a asumir incluido, marcalo como
  pendiente de confirmar, no lo omitas.

### 3. Estrategia de Implementación

- Metodología (Agile/sprints, cascada, híbrido — lo que diga la propuesta).
- Ambientes (DEV/TEST/PROD) y quién los provee.
- Duración estimada y su breakdown en sprints/hitos si la propuesta lo especifica.
- **Hito(s) crítico(s)**: dependencias de alto riesgo que el equipo tiene que conocer desde el
  día 1 (integraciones externas, ventanas de disponibilidad del cliente, etc.).

### 4. Roles y responsabilidades

Equipo Axxon + equipo cliente, con responsabilidad de cada uno. Si algún rol todavía no está
asignado (común en este punto del proyecto), decilo explícitamente ("A designar en Sprint 0")
en vez de inventar un nombre o dejarlo en blanco sin explicación.

### 5. Backlog inicial mapeado al BPC (macro)

Lista de **procesos** (no requerimientos atómicos) del Business Process Catalog de Microsoft
que cubre el proyecto, cada uno con:
- **Proceso BPC** — nivel macro (ej. "10.15 · Manage loan origination"), no un ID de nivel 5.
  Si no tenés certeza del código exacto, usar la skill `bpc-analyser` (si está disponible en
  la sesión) para confirmarlo — no inventar códigos de proceso.
- **Enfoque** — Out-of-the-box / Configuración / Customización / Integración (puede combinar
  más de uno).
- **Peso en puntos** — escala Fibonacci (1, 2, 3, 5, 8, 13, 21...), no horas. Es una referencia
  de tamaño relativo para que `sprint0-analyst` arme el primer sprint plan, no un compromiso
  de alcance ni una estimación de esfuerzo.

El HTML muestra el total automáticamente, con la aclaración explícita ya embebida en el
diseño: **es de referencia, no un compromiso cerrado** — se refina en Fase 1.

### 6. Plan de sesiones de refinamiento

Propuesta de calendario para las sesiones de refinamiento/grooming que preparan el terreno
para que Sprint 0 arranque con el equipo alineado — **es una propuesta de planificación, no
reserva nada en ningún calendario ni sistema real**. Por cada sesión propuesta:

- **Objetivo de la sesión** (ej. "Revisar backlog de originación de crédito con el equipo de
  Sistemas Core del cliente").
- **Participantes requeridos** (roles, no necesariamente nombres si todavía no están
  asignados).
- **Duración estimada.**
- **Épicas/procesos BPC que cubre** (referenciando la tabla de la Sección 5).

Cantidad de sesiones proporcional al tamaño del backlog — como referencia, 1 sesión de 90
minutos cubre razonablemente 3-4 épicas del backlog inicial, no más (si el backlog tiene 6
épicas, proponé 2 sesiones, no una sesión larga).

Si en el momento de generar el documento ya existen Épicas creadas en Azure DevOps (porque se
corrió `backlog-seeder` antes), referenciá sus IDs en esta sección — si todavía no existen, la
sección igual se genera con los procesos BPC de la tabla, sin IDs.

### Handoff a Fase 1 (checklist de cierre)

Un checklist corto (4-6 ítems) de qué tiene que estar listo antes de que el primer chat de
"{Proyecto} - Fase 1 - Plan" arranque: documento aceptado por el Product Owner, environment
DEV aprovisionado, accesos confirmados, primer workshop agendado, **backlog sembrado en Azure
DevOps** (vía la skill `backlog-seeder` — esta skill no crea los work items, solo prepara el
contenido que `backlog-seeder` va a usar). Ajustar según el proyecto — no es una lista fija.

---

## Generación del HTML

1. Armá el diccionario de datos siguiendo la estructura documentada en el docstring de
   `scripts/build_kickoff_brief_html.py` — campos obligatorios: `proyecto`, `cliente`. Todo lo
   demás es opcional y se marca `[Pendiente de confirmar con el cliente]` si falta.
2. Llamá `render_kickoff_brief(data)` y `save(html, "outputs/Kickoff-Brief-{proyecto}.html")`.
3. Si el backlog BPC tiene más de ~10 procesos, considerá si tiene sentido dividirlo
   conceptualmente en el texto (ej. por área funcional) — el HTML no tiene el límite físico de
   una slide, pero una tabla de 30 filas sigue siendo difícil de leer.
4. Compartí el archivo con `present_files` — es el output final.

```python
import sys
sys.path.insert(0, "scripts")
from build_kickoff_brief_html import render_kickoff_brief, save

data = {
    "proyecto": "...", "cliente": "...", "sponsor": "...", "fecha_aprobacion": "...",
    "objetivo": "...",
    "alcance": {"incluido": [...], "fuera": [...]},
    "estrategia": {"metodologia": "...", "ambientes": "...", "duracion": "...", "hitos_criticos": "..."},
    "roles": [{"nombre": "...", "rol": "...", "lado": "Axxon|Cliente", "responsabilidad": "..."}],
    "backlog": [{"proceso_bpc": "...", "enfoque": "...", "peso": 8}],
    "sesiones_refinamiento": [{"objetivo": "...", "participantes": "...", "duracion": "90 minutos", "epicas": "..."}],
    "handoff_checklist": [...],  # opcional, tiene un default razonable
}
save(render_kickoff_brief(data), "outputs/Kickoff-Brief-ClienteX.html")
```

## Restricciones

- No generar el documento sin la propuesta aprobada como input — si el usuario solo tiene un
  RFP sin aprobar, explicá que este documento es posterior a la aprobación, no un sustituto de
  `rfp-manager`/`licensing-analyser` (preventa, fuera de este supraagente).
- No mapear requerimientos atómicos contra el BPC acá — nivel macro únicamente, ver arriba.
- No inventar códigos de proceso BPC — confirmarlos con `bpc-analyser` si está disponible, o
  marcarlos como "a confirmar en Fase 1" si no lo está.
- No comprometer fechas u horas que no estén en la propuesta aprobada — el peso en puntos es
  relativo, nunca lo traduzcas a horas/fechas sin que el usuario lo pida explícitamente.
- El plan de sesiones de refinamiento es una **propuesta**, no una reserva real — no creás
  eventos de calendario ni nada en ningún sistema por generar esta sección.
- No generar el documento sin `proyecto` y `cliente` — son obligatorios.
- No inventar contenido de ninguna sección — todo lo que no venga confirmado por el usuario se
  marca `[Pendiente de confirmar con el cliente]`, nunca se completa a criterio propio.
