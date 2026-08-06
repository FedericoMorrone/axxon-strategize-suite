---
name: kickoff-brief
description: >
  Genera el Kickoff Brief — documento de transición de Ventas a Operaciones en un proyecto
  Dynamics 365 / Power Platform de Axxon Consulting, como PowerPoint con el template de marca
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

## Las 5 secciones (contenido)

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
que cubre el proyect o, cada uno con:
- **Proceso BPC** — nivel macro (ej. "10.15 · Manage loan origination"), no un ID de nivel 5.
  Si no tenés certeza del código exacto, usar la skill `bpc-analyser` (si está disponible en
  la sesión) para confirmarlo — no inventar códigos de proceso.
- **Enfoque** — Out-of-the-box / Configuración / Customización / Integración (puede combinar
  más de uno).
- **Peso en puntos** — escala Fibonacci (1, 2, 3, 5, 8, 13, 21...), no horas. Es una referencia
  de tamaño relativo para que `sprint0-analyst` arme el primer sprint plan, no un compromiso
  de alcance ni una estimación de esfuerzo.

Cerrar con el total de puntos y una aclaración explícita: **es de referencia, no un compromiso
cerrado** — se refina en Fase 1.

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
"Fase 1 - Plan" arranque: documento aceptado por el Product Owner, environment DEV
aprovisionado, accesos confirmados, primer workshop agendado, **backlog sembrado en Azure
DevOps** (vía la skill `backlog-seeder` — esta skill no crea los work items, solo prepara el
contenido que `backlog-seeder` va a usar). Ajustar según el proyecto — no es una lista fija.

---

## Generación del PowerPoint

Este documento se entrega **siempre** como `.pptx`, con el template de marca Axxon 2025
(`assets/axxon-2025-template.pptx`, incluido en esta skill). Antes de generar:

1. Leer `references/template-slide-map.md` — tiene el mapeo exacto de qué slide de la
   plantilla corresponde a cada sección, la paleta de colores oficial, y las reglas de edición.
2. Seguir el flujo de **plantilla existente** de la skill `pptx` (unzip → duplicar slides con
   `add_slide.py` → editar XML → zip → `validate.py --original`) — **no** generar desde cero
   con `pptxgenjs`. Este documento tiene que verse igual a los demás decks de Axxon, no a un
   diseño nuevo.
3. Elegir el layout de Roles (organigrama vs. lista plana) según la estructura real del
   proyecto — no forzar un organigrama si el equipo no tiene esa jerarquía (ver el mapa de
   referencia).
4. Si el backlog BPC tiene más de ~8 procesos, partirlo en dos slides en vez de reducir la
   fuente por debajo de lo legible.
5. Correr el QA completo de la skill `pptx` (content QA con `markitdown` + grep de
   placeholders, file QA con `validate.py --original`, visual QA convirtiendo a imágenes) antes
   de entregar — este documento lo ve el sponsor del cliente, no hay margen para texto de
   ejemplo sin reemplazar.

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
  eventos de calendario ni nada en ningún sistema por generar esta sección. Si el usuario
  quiere convertirlo en algo real (invitaciones, Iterations en Azure DevOps), es una acción
  aparte que no cubre esta skill.
