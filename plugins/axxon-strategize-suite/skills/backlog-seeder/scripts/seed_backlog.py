"""
seed_backlog.py — Crea Épicas + 2-3 User Stories candidatas por Épica en Azure DevOps, a
partir del backlog inicial mapeado al BPC que produce la skill kickoff-brief (Fase 0).

Uso (desde el sandbox de Cowork, con el PAT en la variable de entorno ADO_PAT):

    python seed_backlog.py \
        --organization axxon --project ClienteX \
        --backlog-json backlog.json \
        --dry-run

Sin --dry-run, crea de verdad los work items. `backlog.json` es una lista de objetos:
    [
      {"proceso_bpc": "10.15 · Manage loan origination", "enfoque": "Configuración + Customización", "peso": 21},
      ...
    ]

Las Stories candidatas se derivan descomponiendo `enfoque` por "+" (máximo 3 — componentes
sobrantes se agrupan en la última). Cada una recibe un verbo genérico según el tipo de enfoque
y una porción del peso de la Épica, redondeada a la escala Fibonacci más cercana. Esto NO es
trabajo de Fase 1: no hay criterios de aceptación, no hay trazabilidad a una fuente específica,
no hay desglose en tasks — son candidatas para que sprint0-analyst las confirme, divida, o
descarte, no una estimación real.
"""

from __future__ import annotations

import argparse
import json
import os
import sys

from ado_client import AdoClient, AdoError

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
    No es una estimación real — es una referencia inicial para ordenar el backlog.

    Nota conocida (decisión explícita, no bug): la suma de las porciones redondeadas NO
    necesariamente coincide con `total_peso`. Ej. 21 ÷ 2 = 10.5, que empata exactamente entre
    8 y 13 en la escala Fibonacci — Python's min() rompe el empate a favor del primer valor
    de la lista (8), dando 8+8=16, no 21. Se acepta esta imprecisión porque las Stories son
    candidatas para refinar en Fase 1, no compromisos de esfuerzo — no vale la pena la
    complejidad de un reparto que preserve la suma exacta para un número que igual se va a
    reestimar.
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
    current = []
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
    """Descompone `enfoque` (separado por '+', respetando paréntesis) en 1-3 Stories
    candidatas. Si enfoque no tiene múltiples componentes, devuelve una sola Story (mismo
    comportamiento que antes)."""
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


def build_epic_fields(proceso_bpc: str, enfoque: str, peso: int) -> dict:
    return {
        "Title": proceso_bpc,
        "Description": (
            f"Generado automáticamente en Fase 0 (Kickoff Brief) a partir del backlog inicial "
            f"mapeado al Business Process Catalog. Enfoque propuesto: {enfoque}. "
            f"Peso original de Fase 0: {peso} puntos (referencia para recalibración de "
            f"esfuerzo al cierre de Fase 1 — no editar este número, es la línea base). "
            f"Se refina en Fase 1 (Sprint 0)."
        ),
        # "fase0-peso-{n}" queda como tag parseable — la Description es para lectura humana,
        # el tag es lo que lee la skill de recalibración de esfuerzo sin tener que parsear texto libre.
        "Tags": f"{enfoque}; fase0-peso-{peso}",
    }


def build_story_fields(story: dict, total_peso: int, n_stories: int) -> dict:
    return {
        "Title": f"{story['title']} — candidata, a refinar en Fase 1",
        "Microsoft.VSTS.Scheduling.StoryPoints": story["points"],
        "Description": (
            f"Story candidata generada en Fase 0 a partir del enfoque '{story['enfoque_component']}'. "
            f"Peso repartido automáticamente entre {n_stories} candidata(s) de esta Épica "
            f"(peso total de la Épica: {total_peso}) — NO es una estimación real, es una "
            f"referencia para ordenar el backlog. El desglose real en tasks, criterios de "
            f"aceptación, y la decisión de confirmar/dividir/descartar esta candidata es "
            f"trabajo de sprint0-analyst (d365-requirements-analyst + bpc-analyser) en Fase 1 "
            f"— no completar esto a mano todavía."
        ),
    }


def seed(client: AdoClient, backlog: list[dict], dry_run: bool) -> list[dict]:
    results = []
    for row in backlog:
        proceso = row["proceso_bpc"]
        enfoque = row.get("enfoque", "")
        peso = row.get("peso", 0)
        candidate_stories = derive_candidate_stories(proceso, enfoque, peso)

        if dry_run:
            results.append({
                "proceso_bpc": proceso, "action": "dry-run",
                "epic_id": None, "story_ids": None,
                "candidate_titles": [s["title"] for s in candidate_stories],
                "candidate_points": [s["points"] for s in candidate_stories],
            })
            continue

        try:
            epic = client.create_work_item("Epic", build_epic_fields(proceso, enfoque, peso))
            story_ids = []
            for story in candidate_stories:
                story_wi = client.create_work_item(
                    "User Story",
                    build_story_fields(story, peso, len(candidate_stories)),
                )
                client.link_work_items(parent_id=epic.id, child_id=story_wi.id)
                story_ids.append(story_wi.id)
            results.append({
                "proceso_bpc": proceso, "action": "created",
                "epic_id": epic.id, "epic_url": epic.url,
                "story_ids": story_ids,
            })
        except AdoError as exc:
            results.append({"proceso_bpc": proceso, "action": "error", "error": exc.message})

    return results


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--organization", default=os.environ.get("ADO_ORG"),
                         help="Default: variable de entorno ADO_ORG")
    parser.add_argument("--project", default=os.environ.get("ADO_PROJECT"),
                         help="Default: variable de entorno ADO_PROJECT")
    parser.add_argument("--backlog-json", required=True, help="Path a un JSON con la lista de procesos BPC")
    parser.add_argument("--dry-run", action="store_true", help="No crea nada, solo valida el input")
    args = parser.parse_args()

    if not args.organization or not args.project:
        print("ERROR: falta --organization/--project o las variables ADO_ORG/ADO_PROJECT.", file=sys.stderr)
        return 1

    pat = os.environ.get("ADO_PAT")
    if not pat and not args.dry_run:
        print("ERROR: falta la variable de entorno ADO_PAT.", file=sys.stderr)
        return 1

    with open(args.backlog_json, encoding="utf-8") as f:
        backlog = json.load(f)

    client = AdoClient(organization=args.organization, project=args.project, pat=pat or "dry-run") \
        if not args.dry_run else None

    if args.dry_run:
        total_stories = 0
        print(f"[dry-run] Se crearían {len(backlog)} Épicas con sus Stories candidatas:")
        for row in backlog:
            candidates = derive_candidate_stories(row["proceso_bpc"], row.get("enfoque", ""), row.get("peso", 0))
            total_stories += len(candidates)
            print(f"  - Epic: {row['proceso_bpc']}")
            for s in candidates:
                print(f"      · Story: {s['title']}  (peso: {s['points']})")
        print(f"\nTotal: {len(backlog)} Épicas, {total_stories} Stories candidatas.")
        return 0

    results = seed(client, backlog, dry_run=False)
    ok = [r for r in results if r["action"] == "created"]
    errors = [r for r in results if r["action"] == "error"]

    total_stories_created = sum(len(r["story_ids"]) for r in ok)
    print(f"Creadas {len(ok)} Épicas con {total_stories_created} Stories candidatas. Errores: {len(errors)}.")
    for r in ok:
        story_list = ", ".join(f"#{sid}" for sid in r["story_ids"])
        print(f"  ✓ Epic #{r['epic_id']} — {r['proceso_bpc']} — Stories: {story_list}")
    for r in errors:
        print(f"  ✗ {r['proceso_bpc']}: {r['error']}", file=sys.stderr)

    return 1 if errors else 0


if __name__ == "__main__":
    raise SystemExit(main())
