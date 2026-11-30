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
    python plan_backlog.py --backlog-json backlog.json --process agile

`--process` (agile | scrum | basic | cmmi, o env ADO_PROCESS) es obligatorio: define el tipo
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


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--backlog-json", required=True, help="Path a un JSON con la lista de procesos BPC")
    add_process_argument(parser)
    args = parser.parse_args()

    if not args.process:
        print("ERROR: falta --process (agile | scrum | basic | cmmi) o ADO_PROCESS. Se ve en "
              "Azure DevOps → Project settings → Process. No se asume Agile.", file=sys.stderr)
        return 1
    process = get_process(args.process)

    with open(args.backlog_json, encoding="utf-8") as f:
        backlog = json.load(f)

    plan = build_plan(backlog, process)

    total_stories = sum(len(e["stories"]) for e in plan)
    print(f"# Plan ({args.process}): {len(plan)} Épicas, {total_stories} "
          f"{process['requirement_type']} candidatas", file=sys.stderr)
    print(json.dumps(plan, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
