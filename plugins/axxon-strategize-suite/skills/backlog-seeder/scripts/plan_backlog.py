"""
plan_backlog.py — Calcula el plan de Épicas + Stories candidatas a partir del backlog de
Fase 0 (Kickoff Brief), y lo devuelve como JSON listo para que Claude ejecute llamando
directo a las tools del servidor MCP oficial de Azure DevOps (microsoft/azure-devops-mcp) —
sin PAT ni HTTP directo (guía de instalación: references/ado-mcp-setup.md del plugin).

Este script NO toca Azure DevOps — no hace ningún request de red. Solo calcula: qué Épicas,
qué Stories candidatas (descomponiendo el campo Enfoque), y con qué fields exactos hay que
llamar a `wit_work_item_write`. Quien ejecuta el plan (Claude, en la conversación) es quien
llama a las tools MCP reales, no este script.

Uso:
    python plan_backlog.py --fuente --mcp si|no [--organizacion ORG --project PROY]
        decide la fuente del backlog (ADO o backlog local) con la regla de FEAT-001
    python plan_backlog.py --backlog-json backlog.json --process agile
        fuente ADO: imprime el plan de llamadas MCP
    python plan_backlog.py --backlog-json backlog.json --local [--process agile]
        fuente local: guarda Épicas y candidatas en .d365-backlog/backlog.json (no duplica)
    python plan_backlog.py --pendientes
        cuántos ítems del backlog local faltan publicar (para ofrecer backlog-publisher)

Con fuente ADO, `--process` (agile | scrum | basic | cmmi, o env ADO_PROCESS) es obligatorio: define el tipo
de requerimiento (User Story / Product Backlog Item / Issue / Requirement) y el campo de
esfuerzo (Story Points / Effort / Size) — ver process_map.py y el contrato ADO §9.

`backlog.json`:
    [
      {"proceso_bpc": "10.15 · Manage loan origination", "enfoque": "Configuración + Customización", "peso": 21},
      ...
    ]

Las Stories candidatas se derivan descomponiendo `enfoque` por "+" (máximo 3, respetando
paréntesis — máximo 3 componentes, sobrantes se agrupan en el último). Cada una recibe un
verbo genérico según el tipo de enfoque y una porción del peso, redondeada a Fibonacci. Esto
NO es trabajo de Fase 1: sin criterios de aceptación, sin trazabilidad a fuente — son
candidatas para que sprint0-analyst las confirme/divida/descarte en Fase 1.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import backlog_local as bl
from process_map import add_process_argument, get_process

MAX_STORIES_PER_EPIC = 3
FIBONACCI_SCALE = [1, 2, 3, 5, 8, 13, 21, 34, 55]

ENFOQUE_VERB_MAP = {
    "configuración": "Configurar",
    "configuracion": "Configurar",
    "customización": "Customizar",
    "customizacion": "Customizar",
    "integración": "Integrar",
    "integracion": "Integrar",
    "out-of-the-box": "Habilitar (OOTB)",
    "ootb": "Habilitar (OOTB)",
    "migración": "Migrar",
    "migracion": "Migrar",
    "seguridad": "Configurar seguridad para",
}


def nearest_fibonacci(value: float) -> int:
    return min(FIBONACCI_SCALE, key=lambda f: abs(f - value))


def split_points(total_peso: int, n: int) -> list[int]:
    """Reparte el peso total entre n Stories, cada porción redondeada a Fibonacci.
    No es una estimación real — referencia inicial para ordenar el backlog.

    Nota conocida (decisión explícita, no bug): la suma de las porciones redondeadas NO
    necesariamente coincide con `total_peso` — ver CHANGELOG de axxon-strategize-suite v0.3.0
    para el detalle del caso de empate exacto en la escala Fibonacci. Se acepta esta
    imprecisión: son candidatas para refinar en Fase 1, no compromisos de esfuerzo.
    """
    if n <= 1:
        return [total_peso]
    raw_share = total_peso / n
    return [nearest_fibonacci(raw_share) for _ in range(n)]


def verb_for_component(component: str) -> str:
    low = component.lower()
    for key, verb in ENFOQUE_VERB_MAP.items():
        if key in low:
            return verb
    return component.strip().capitalize()


def split_respecting_parens(text: str) -> list[str]:
    """Divide `text` por '+', pero nunca adentro de paréntesis — 'Configuración (Business
    Rules + Power Automate)' es UN solo componente, no dos rotos a la mitad."""
    parts: list[str] = []
    current: list[str] = []
    depth = 0
    for ch in text:
        if ch == "(":
            depth += 1
            current.append(ch)
        elif ch == ")":
            depth = max(0, depth - 1)
            current.append(ch)
        elif ch == "+" and depth == 0:
            parts.append("".join(current))
            current = []
        else:
            current.append(ch)
    parts.append("".join(current))
    return [p.strip() for p in parts if p.strip()]


def derive_candidate_stories(proceso_bpc: str, enfoque: str, peso: int) -> list[dict]:
    components = split_respecting_parens(enfoque)
    if not components:
        components = [enfoque.strip() or "Implementación"]
    if len(components) > MAX_STORIES_PER_EPIC:
        head = components[: MAX_STORIES_PER_EPIC - 1]
        tail = " + ".join(components[MAX_STORIES_PER_EPIC - 1 :])
        components = head + [tail]

    points = split_points(peso, len(components))
    stories = []
    for component, pts in zip(components, points):
        verb = verb_for_component(component)
        stories.append({
            "title": f"{verb} — {proceso_bpc}",
            "points": pts,
            "enfoque_component": component,
        })
    return stories


def build_epic_call(proceso_bpc: str, enfoque: str, peso: int) -> dict:
    """Payload exacto para wit_work_item_write, action=create, workItemType=Epic."""
    description = (
        f"Generado automáticamente en Fase 0 (Kickoff Brief) a partir del backlog inicial "
        f"mapeado al Business Process Catalog. Enfoque propuesto: {enfoque}. "
        f"Peso original de Fase 0: {peso} puntos (referencia para recalibración de esfuerzo "
        f"al cierre de Fase 1 — no editar este número, es la línea base). "
        f"Se refina en Fase 1 (Sprint 0)."
    )
    return {
        "tool": "wit_work_item_write",
        "action": "create",
        "workItemType": "Epic",
        "fields": [
            {"name": "System.Title", "value": proceso_bpc},
            {"name": "System.Description", "value": description, "format": "Markdown"},
            # "fase0-peso-{n}" queda como tag parseable — lo lee effort-recalibration sin
            # tener que parsear texto libre de la Description.
            {"name": "System.Tags", "value": f"{enfoque}; fase0-peso-{peso}"},
        ],
    }


def build_story_call(story: dict, total_peso: int, n_stories: int, process: dict) -> dict:
    """Payload exacto para wit_work_item_write, action=create, del tipo de requerimiento
    del proceso (User Story / Product Backlog Item / Issue / Requirement)."""
    description = (
        f"Story candidata generada en Fase 0 a partir del enfoque '{story['enfoque_component']}'. "
        f"Peso repartido automáticamente entre {n_stories} candidata(s) de esta Épica "
        f"(peso total de la Épica: {total_peso}) — NO es una estimación real, es una "
        f"referencia para ordenar el backlog. El desglose real en tasks, criterios de "
        f"aceptación, y la decisión de confirmar/dividir/descartar esta candidata es "
        f"trabajo de sprint0-analyst (d365-requirements-analyst + bpc-analyser) en Fase 1 "
        f"— no completar esto a mano todavía."
    )
    return {
        "tool": "wit_work_item_write",
        "action": "create",
        "workItemType": process["requirement_type"],
        "fields": [
            {"name": "System.Title", "value": f"{story['title']} — candidata, a refinar en Fase 1"},
            {"name": process["effort_field"], "value": str(story["points"])},
            {"name": "System.Description", "value": description, "format": "Markdown"},
        ],
    }


def build_plan(backlog: list[dict], process: dict) -> list[dict]:
    plan = []
    for row in backlog:
        proceso = row["proceso_bpc"]
        enfoque = row.get("enfoque", "")
        peso = row.get("peso", 0)
        candidates = derive_candidate_stories(proceso, enfoque, peso)

        plan.append({
            "proceso_bpc": proceso,
            "epic_call": build_epic_call(proceso, enfoque, peso),
            "stories": [
                {
                    "title": s["title"],
                    "points": s["points"],
                    "create_call": build_story_call(s, peso, len(candidates), process),
                    # Se completa DESPUÉS de crear la Epic real — Claude lo linkea con
                    # wit_work_item_link_write(action=link) usando el ID recién creado.
                    "link_note": "Linkear a la Epic de esta fila con wit_work_item_link_write, action=link",
                }
                for s in candidates
            ],
        })
    return plan


# ---------------------------------------------------------------------------
# Backlog local (FEAT-001, T-2): sin ADO, el plan se guarda en .d365-backlog/backlog.json
# ---------------------------------------------------------------------------

TITULO_CANDIDATA = "{titulo} — candidata, a refinar en Fase 1"


def _siguiente_id(items: list[dict], prefijo: str) -> int:
    nums = [int(i["id"].split("-")[1]) for i in items
            if isinstance(i, dict) and str(i.get("id", "")).startswith(prefijo + "-")]
    return max(nums, default=0) + 1


def agregar_al_backlog_local(backlog: dict, filas: list[dict]) -> dict:
    """Suma al backlog local una Épica por proceso BPC y sus candidatas. No duplica: una Épica
    con el mismo título (el proceso BPC) ya presente no se vuelve a agregar, ni sus candidatas.
    Devuelve {"agregadas": [ids de Épica], "ya_estaban": [títulos]}."""
    titulos = {e.get("titulo") for e in backlog["epicas"]}
    agregadas, ya_estaban = [], []
    n_ep = _siguiente_id(backlog["epicas"], "EP")
    n_us = _siguiente_id(backlog["historias"], "US")
    for row in filas:
        proceso = row["proceso_bpc"]
        if proceso in titulos:
            ya_estaban.append(proceso)
            continue
        enfoque = row.get("enfoque", "")
        peso = row.get("peso", 0)
        eid = f"EP-{n_ep:02d}"
        n_ep += 1
        backlog["epicas"].append({"id": eid, "titulo": proceso, "proceso_bpc": proceso,
                                  "enfoque": enfoque, "peso_fase0": peso, "estado": "borrador"})
        candidatas = derive_candidate_stories(proceso, enfoque, peso)
        for c in candidatas:
            componente = c["enfoque_component"]
            backlog["historias"].append({
                "id": f"US-{n_us:02d}", "epica": eid, "tipo": "candidata",
                "titulo": TITULO_CANDIDATA.format(titulo=c["title"]),
                "descripcion": (f"Candidata de Fase 0 a partir del enfoque «{componente}». "
                                f"Peso repartido entre {len(candidatas)} candidata(s) de la Épica "
                                f"(peso total: {peso}): referencia para ordenar, no una estimación. "
                                "La confirma, divide o descarta sprint0-analyst en Fase 1."),
                "esfuerzo": c["points"], "estado": "borrador"})
            n_us += 1
        titulos.add(proceso)
        agregadas.append(eid)
    return {"agregadas": agregadas, "ya_estaban": ya_estaban}


def validar_filas(filas) -> list[str]:
    """Errores de la tabla de entrada (Proceso BPC / Enfoque / Peso), antes de usarla."""
    if not isinstance(filas, list):
        return ["el JSON de entrada tiene que ser una lista de filas."]
    errores = []
    for n, row in enumerate(filas, 1):
        if not isinstance(row, dict):
            errores.append(f"fila {n}: tiene que ser un objeto.")
            continue
        if not isinstance(row.get("proceso_bpc"), str) or not row["proceso_bpc"].strip():
            errores.append(f"fila {n}: falta proceso_bpc.")
        peso = row.get("peso", 0)
        if not isinstance(peso, (int, float)) or isinstance(peso, bool) or peso < 0:
            errores.append(f"fila {n}: peso tiene que ser un número ≥ 0.")
        if "enfoque" in row and not isinstance(row["enfoque"], str):
            errores.append(f"fila {n}: enfoque tiene que ser texto.")
    return errores


def _error_lista(titulo: str, errores: list[str]) -> int:
    print(f"ERROR: {titulo}", file=sys.stderr)
    for e in errores:
        print(f"  - {e}", file=sys.stderr)
    return 1


def pendientes(backlog: dict) -> list[str]:
    """Ids del backlog local que todavía no se publicaron (las candidatas reemplazadas no cuentan)."""
    return [i["id"] for i in backlog.get("epicas", []) + backlog.get("historias", [])
            if i.get("estado", "borrador") == "borrador"]


def _salida(datos: dict) -> None:
    print(json.dumps(datos, indent=2, ensure_ascii=False))


def main() -> int:
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8", errors="replace")
        except (AttributeError, ValueError):
            pass
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    modo = parser.add_mutually_exclusive_group()
    modo.add_argument("--fuente", action="store_true", help="Decide la fuente del backlog (ADO o local)")
    modo.add_argument("--local", nargs="?", const=str(bl.RUTA_POR_DEFECTO), metavar="RUTA",
                      help="Guarda el plan en el backlog local (default: .d365-backlog/backlog.json)")
    modo.add_argument("--pendientes", nargs="?", const=str(bl.RUTA_POR_DEFECTO), metavar="RUTA",
                      help="Lista los ítems del backlog local sin publicar")
    parser.add_argument("--backlog-json", help="Path a un JSON con la lista de procesos BPC")
    parser.add_argument("--mcp", choices=("si", "no"), help="Con --fuente: ¿responde el MCP de Azure DevOps?")
    parser.add_argument("--organizacion", help="Con --fuente: organización de ADO (si no, la de .d365-project.md)")
    parser.add_argument("--project", help="Con --fuente: Project de ADO (si no, el de .d365-project.md)")
    parser.add_argument("--proyecto-md", default=".d365-project.md", help="Ruta de .d365-project.md")
    parser.add_argument("--backlog", default=str(bl.RUTA_POR_DEFECTO),
                        help="Con --fuente: ruta del backlog local para contar pendientes")
    parser.add_argument("--nombre-proyecto", default="", help="Con --local: nombre del proyecto para un backlog nuevo")
    add_process_argument(parser)
    args = parser.parse_args()

    if args.fuente:
        if not args.mcp:
            print("ERROR: --fuente necesita --mcp si|no (¿responde el MCP de Azure DevOps?).", file=sys.stderr)
            return 1
        org_md, proy_md = bl.ado_desde_proyecto(args.proyecto_md)
        fuente, motivo = bl.fuente_backlog(args.organizacion or org_md, args.project or proy_md, args.mcp == "si")
        datos = {"fuente": fuente, "motivo": motivo}
        ruta = Path(args.backlog)
        if fuente == "ado" and ruta.exists():
            try:
                datos["pendientes_locales"] = len(pendientes(bl.cargar(ruta)))
            except bl.ErrorBacklog as e:
                datos["error_backlog_local"] = str(e)
        _salida(datos)
        return 0

    if args.pendientes:
        ruta = Path(args.pendientes)
        if not ruta.exists():
            _salida({"pendientes": []})
            return 0
        try:
            _salida({"pendientes": pendientes(bl.cargar(ruta))})
        except bl.ErrorBacklog as e:
            print(f"ERROR: {e}", file=sys.stderr)
            return 1
        return 0

    if not args.backlog_json:
        print("ERROR: falta --backlog-json.", file=sys.stderr)
        return 1
    with open(args.backlog_json, encoding="utf-8") as f:
        filas = json.load(f)
    errores_filas = validar_filas(filas)
    if errores_filas:
        return _error_lista(f"'{args.backlog_json}' tiene filas inválidas:", errores_filas)

    if args.local:
        ruta = Path(args.local)
        if args.process:
            get_process(args.process)  # valida el nombre del proceso
        try:
            backlog = bl.cargar(ruta) if ruta.exists() else bl.vacio(args.nombre_proyecto, args.process)
        except bl.ErrorBacklog as e:
            print(f"ERROR: {e}", file=sys.stderr)
            return 1
        errores_previos = bl.validar(backlog)
        if errores_previos:
            return _error_lista(f"el backlog local '{ruta}' ya es inválido; corregilo antes de sumar Épicas:",
                                errores_previos)
        guardado = (backlog.get("proceso") or "").lower()
        if args.process and guardado and guardado != args.process.lower():
            print(f"ERROR: el backlog local está en proceso '{backlog['proceso']}' y se pidió "
                  f"'{args.process}'. Si el proceso del proyecto cambió, se corrige en el backlog local "
                  "antes de sumar Épicas.", file=sys.stderr)
            return 1
        if args.process and not guardado:
            backlog["proceso"] = args.process
        resultado = agregar_al_backlog_local(backlog, filas)
        errores = bl.guardar(backlog, ruta)
        if errores:
            return _error_lista("el backlog local quedaría inválido; no se guardó:", errores)
        _salida({"fuente": "local", "backlog": str(ruta), "vista": str(bl.ruta_vista(ruta)), **resultado,
                 "epicas_total": len(backlog["epicas"]), "historias_total": len(backlog["historias"])})
        return 0

    if not args.process:
        print("ERROR: falta --process (agile | scrum | basic | cmmi) o ADO_PROCESS. Se ve en "
              "Azure DevOps → Project settings → Process. No se asume Agile.", file=sys.stderr)
        return 1
    process = get_process(args.process)

    plan = build_plan(filas, process)

    total_stories = sum(len(e["stories"]) for e in plan)
    print(f"# Plan ({args.process}): {len(plan)} Épicas, {total_stories} "
          f"{process['requirement_type']} candidatas", file=sys.stderr)
    print(json.dumps(plan, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
