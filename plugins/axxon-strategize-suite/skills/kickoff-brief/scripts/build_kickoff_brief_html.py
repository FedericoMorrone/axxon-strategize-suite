"""
build_kickoff_brief_html.py — Genera el Kickoff Brief como HTML autocontenido, con la marca
Axxon 2025 (misma paleta/tipografía que fdd-builder, blueprint-builder, effort-recalibration
en axxon-sprint0-suite).

Reemplaza la generación en PowerPoint de versiones anteriores de esta skill — el flujo de
plantilla real (unzip → add_slide.py → editar XML → zip → validate.py) tomaba ~85 pasos y
mucho tiempo para el primer documento que ve un consultor nuevo usando el agente. HTML directo
resuelve eso: un solo script, sin manipulación de OOXML.

El template `.pptx` real (assets/axxon-2025-template.pptx) y su mapa de slides
(references/template-slide-map.md) quedan como referencia de diseño — ya no se usan para
generar.
"""

from __future__ import annotations

import html as html_lib
from pathlib import Path

PENDIENTE = '<span class="pendiente">[Pendiente de confirmar con el cliente]</span>'


def _esc(value) -> str:
    if value is None:
        return PENDIENTE
    return html_lib.escape(str(value))


CSS = """
@import url('https://fonts.googleapis.com/css2?family=Bebas+Neue&display=swap');

:root {
  --axx-blue: #000FC4; --axx-navy: #002060; --axx-bg: #FFFFFF; --axx-text: #0C0C0C;
  --axx-muted: #6B6B6B; --axx-border: #E0E0E0; --axx-green: #177E44; --axx-orange: #F06D26;
}
* { box-sizing: border-box; }
body { font-family: 'Segoe UI', sans-serif; color: var(--axx-text); background: var(--axx-bg); margin: 0; line-height: 1.65; }
.doc { max-width: 960px; margin: 0 auto; padding: 0 32px 64px; }

.doc-header { padding: 48px 0 8px; }
.wordmark { font-family: 'Bebas Neue', sans-serif; font-weight: 400; color: var(--axx-blue); font-size: 22px; letter-spacing: 1px; margin-bottom: 8px; }
.doc-title-block h1 {
  font-family: 'Bebas Neue', sans-serif; font-weight: 400; letter-spacing: 0.5px;
  color: var(--axx-blue); text-transform: uppercase; font-size: 42px; margin: 0 0 6px;
}
.doc-title-block .subtitle { color: var(--axx-muted); font-size: 15px; margin: 0 0 16px; }
.meta-grid { display: table; width: 100%; border-spacing: 0; margin: 16px 0 8px; }
.meta-row { display: table-row; }
.meta-cell { display: table-cell; padding: 4px 24px 4px 0; font-size: 13.5px; }
.meta-cell b { color: var(--axx-navy); }

.toc { background: #F7F8FC; border-radius: 8px; padding: 20px 24px; margin: 28px 0; }
.toc h2 { font-size: 13px; text-transform: uppercase; color: var(--axx-muted); margin: 0 0 10px; letter-spacing: 0.5px; }
.toc ul { columns: 2; margin: 0; padding-left: 20px; font-size: 14px; }
.toc a { color: var(--axx-text); text-decoration: none; }
.toc a:hover { color: var(--axx-blue); }

.section { margin: 44px 0; }
.section h2 {
  font-family: 'Bebas Neue', sans-serif; font-weight: 400; letter-spacing: 0.5px;
  color: var(--axx-navy); text-transform: uppercase; font-size: 26px;
  border-bottom: 3px solid var(--axx-blue); padding-bottom: 8px; margin-bottom: 16px;
}
.section h3 { color: var(--axx-navy); font-weight: 600; font-size: 16.5px; margin: 20px 0 8px; }
.section p { margin: 8px 0; font-size: 15px; }
.section ul, .section ol { margin: 8px 0; padding-left: 24px; font-size: 15px; }
.lead { font-size: 17px; color: var(--axx-navy); font-weight: 600; }

.axx-table { width: 100%; border-collapse: collapse; margin: 12px 0 16px; font-size: 14px; }
.axx-table th { background: var(--axx-navy); color: white; text-align: left; padding: 8px 12px; font-weight: 600; }
.axx-table td { padding: 8px 12px; border-bottom: 1px solid var(--axx-border); vertical-align: top; }
.axx-table tr:nth-child(even) td { background: #F7F8FC; }
.axx-table td.num { text-align: right; font-variant-numeric: tabular-nums; }

.session-card {
  background: #F7F8FC; border-left: 4px solid var(--axx-blue); border-radius: 6px;
  padding: 14px 18px; margin: 12px 0;
}
.session-card h4 { margin: 0 0 6px; color: var(--axx-navy); font-size: 15px; }
.session-card .session-meta { font-size: 13px; color: var(--axx-muted); margin: 2px 0; }

.total-box {
  background: #E8ECFF; border-radius: 8px; padding: 16px 20px; margin: 16px 0;
  display: flex; justify-content: space-between; align-items: center;
}
.total-box .total-value { font-family: 'Bebas Neue', sans-serif; font-size: 28px; color: var(--axx-blue); }
.total-box .total-note { font-size: 12.5px; color: var(--axx-muted); max-width: 480px; text-align: right; }

.checklist { list-style: none; padding-left: 0; margin: 12px 0; }
.checklist li {
  padding: 8px 0 8px 30px; position: relative; font-size: 14.5px;
  border-bottom: 1px solid var(--axx-border);
}
.checklist li::before {
  content: "☐"; position: absolute; left: 0; color: var(--axx-blue); font-size: 16px;
}

.pendiente { color: #B8860B; font-style: italic; }
.out-of-scope-box {
  background: #FBE3EC; border-left: 4px solid #E30082; border-radius: 6px;
  padding: 12px 16px; margin: 12px 0; font-size: 14px;
}

.doc-footer {
  display: flex; justify-content: space-between; align-items: center;
  margin-top: 56px; padding-top: 20px; border-top: 1px solid var(--axx-border);
  color: var(--axx-muted); font-size: 12px;
}
"""


def _section(number: str, title: str, body_html: str) -> str:
    return f'<section class="section" id="s{number}"><h2>{number}. {_esc(title)}</h2>{body_html}</section>'


def _sec_objetivo(data: dict) -> str:
    texto = data.get("objetivo")
    return _section("1", "Objetivo", f'<p class="lead">{_esc(texto)}</p>' if texto else f"<p>{PENDIENTE}</p>")


def _sec_alcance(data: dict) -> str:
    alcance = data.get("alcance") or {}
    incluido = alcance.get("incluido") or []
    fuera = alcance.get("fuera") or []
    body = "<h3>Incluido</h3>"
    body += "<ul>" + "".join(f"<li>{_esc(i)}</li>" for i in incluido) + "</ul>" if incluido else f"<p>{PENDIENTE}</p>"
    body += "<h3>Explícitamente fuera de alcance</h3>"
    if fuera:
        items = "".join(f"<li>{_esc(i)}</li>" for i in fuera)
        body += f'<div class="out-of-scope-box"><ul style="margin:0">{items}</ul></div>'
    else:
        body += f"<p>{PENDIENTE}</p>"
    return _section("2", "Alcance", body)


def _sec_estrategia(data: dict) -> str:
    e = data.get("estrategia") or {}
    rows = [
        ("Metodología", e.get("metodologia")),
        ("Ambientes", e.get("ambientes")),
        ("Duración estimada", e.get("duracion")),
        ("Hitos críticos", e.get("hitos_criticos")),
    ]
    body = "".join(
        f'<div class="meta-row"><div class="meta-cell" style="width:200px"><b>{_esc(k)}</b></div>'
        f'<div class="meta-cell">{_esc(v) if v else PENDIENTE}</div></div>'
        for k, v in rows
    )
    return _section("3", "Estrategia de Implementación", f'<div class="meta-grid">{body}</div>')


def _sec_roles(data: dict) -> str:
    roles = data.get("roles") or []
    if not roles:
        return _section("4", "Roles y responsabilidades", f"<p>{PENDIENTE}</p>")
    rows = "".join(
        f"<tr><td>{_esc(r.get('nombre') or 'A designar en Sprint 0')}</td>"
        f"<td>{_esc(r.get('rol'))}</td><td>{_esc(r.get('lado'))}</td>"
        f"<td>{_esc(r.get('responsabilidad'))}</td></tr>"
        for r in roles
    )
    table = f'<table class="axx-table"><thead><tr><th>Nombre</th><th>Rol</th><th>Lado</th><th>Responsabilidad</th></tr></thead><tbody>{rows}</tbody></table>'
    return _section("4", "Roles y responsabilidades", table)


def _sec_backlog(data: dict) -> str:
    backlog = data.get("backlog") or []
    if not backlog:
        return _section("5", "Backlog inicial mapeado al BPC (macro)", f"<p>{PENDIENTE}</p>")
    rows = "".join(
        f"<tr><td>{_esc(b.get('proceso_bpc'))}</td><td>{_esc(b.get('enfoque'))}</td>"
        f"<td class='num'>{_esc(b.get('peso'))}</td></tr>"
        for b in backlog
    )
    total = sum(b.get("peso", 0) for b in backlog if isinstance(b.get("peso"), (int, float)))
    table = f'<table class="axx-table"><thead><tr><th>Proceso BPC</th><th>Enfoque</th><th>Peso</th></tr></thead><tbody>{rows}</tbody></table>'
    total_box = (
        f'<div class="total-box"><span class="total-value">{total} pts</span>'
        f'<span class="total-note">Referencia de tamaño relativo para el primer sprint plan — '
        f'no es un compromiso de alcance ni una estimación de esfuerzo. Se refina en Fase 1.</span></div>'
    )
    return _section("5", "Backlog inicial mapeado al BPC (macro)", table + total_box)


def _sec_refinamiento(data: dict) -> str:
    sesiones = data.get("sesiones_refinamiento") or []
    if not sesiones:
        return _section("6", "Plan de sesiones de refinamiento", f"<p>{PENDIENTE}</p>")
    cards = ""
    for s in sesiones:
        cards += (
            f'<div class="session-card"><h4>{_esc(s.get("objetivo"))}</h4>'
            f'<p class="session-meta"><b>Participantes:</b> {_esc(s.get("participantes"))}</p>'
            f'<p class="session-meta"><b>Duración:</b> {_esc(s.get("duracion", "90 minutos"))}</p>'
            f'<p class="session-meta"><b>Épicas/procesos que cubre:</b> {_esc(s.get("epicas"))}</p></div>'
        )
    note = '<p class="session-meta" style="margin-top:12px"><i>Propuesta de calendario — no reserva nada en ningún sistema real.</i></p>'
    return _section("6", "Plan de sesiones de refinamiento", cards + note)


def _sec_handoff(data: dict) -> str:
    items = data.get("handoff_checklist") or [
        "Documento aceptado por el Product Owner",
        "Environment DEV aprovisionado",
        "Accesos confirmados para el equipo",
        "Primer workshop de refinamiento agendado",
        "Backlog sembrado en Azure DevOps (vía backlog-seeder)",
    ]
    lis = "".join(f"<li>{_esc(i)}</li>" for i in items)
    return _section("7", "Handoff a Fase 1 — checklist de cierre", f'<ul class="checklist">{lis}</ul>')


def render_kickoff_brief(data: dict) -> str:
    for required in ("proyecto", "cliente"):
        if not data.get(required):
            raise ValueError(f"Falta '{required}' — es obligatorio, no se genera el Kickoff Brief sin esto.")

    sections = "".join([
        _sec_objetivo(data),
        _sec_alcance(data),
        _sec_estrategia(data),
        _sec_roles(data),
        _sec_backlog(data),
        _sec_refinamiento(data),
        _sec_handoff(data),
    ])

    toc_items = [
        "Objetivo", "Alcance", "Estrategia de Implementación", "Roles y responsabilidades",
        "Backlog inicial (BPC macro)", "Plan de sesiones de refinamiento", "Handoff a Fase 1",
    ]
    toc = "".join(f'<li><a href="#s{i+1}">{t}</a></li>' for i, t in enumerate(toc_items))

    meta = (
        f'<div class="meta-grid">'
        f'<div class="meta-row"><div class="meta-cell"><b>Cliente:</b> {_esc(data.get("cliente"))}</div>'
        f'<div class="meta-cell"><b>Sponsor:</b> {_esc(data.get("sponsor")) if data.get("sponsor") else PENDIENTE}</div></div>'
        f'<div class="meta-row"><div class="meta-cell"><b>Fecha de aprobación:</b> {_esc(data.get("fecha_aprobacion")) if data.get("fecha_aprobacion") else PENDIENTE}</div>'
        f'<div class="meta-cell"><b>Generado:</b> {_esc(data.get("fecha_generacion", ""))}</div></div>'
        f'</div>'
    )

    return f"""<!DOCTYPE html>
<html lang="es">
<head>
<meta charset="UTF-8" />
<title>Kickoff Brief — {_esc(data.get('proyecto'))}</title>
<style>{CSS}</style>
</head>
<body>
<div class="doc">
  <header class="doc-header">
    <div class="wordmark">AXXON</div>
    <div class="doc-title-block">
      <h1>Kickoff Brief</h1>
      <p class="subtitle">{_esc(data.get('proyecto'))} — Transición Ventas → Operaciones</p>
    </div>
    {meta}
  </header>

  <nav class="toc"><h2>Contenido</h2><ul>{toc}</ul></nav>

  {sections}

  <footer class="doc-footer">
    <span>Axxon Dataverse Agent — Axxon Consulting</span>
    <span>www.axxonconsulting.com</span>
  </footer>
  <p class="sello-version" style="color:#6B6B6B;font-size:11px;text-align:right;margin:8px 0 0;">{html_lib.escape(sello_version("kickoff-brief"))}</p>
</div>
</body>
</html>"""


def sello_version(skill: str) -> str:
    """Pie de trazabilidad (AB#45582): skill, plugin y versión de su plugin.json, y fecha.

    El plugin.json se busca en la raíz del plugin (scripts/ → skill/ → skills/ → plugin/).
    """
    import datetime
    import json as _json
    raiz = Path(__file__).resolve().parents[3]
    try:
        meta = _json.loads((raiz / ".claude-plugin" / "plugin.json").read_text(encoding="utf-8"))
        plugin = f"{meta.get('name', '?')} v{meta.get('version', '?')}"
    except (OSError, ValueError):
        plugin = "versión desconocida"
    return f"Generado con {skill} · {plugin} · {datetime.date.today().isoformat()}"


def save(html_content: str, path: str) -> None:
    Path(path).write_text(html_content, encoding="utf-8")
