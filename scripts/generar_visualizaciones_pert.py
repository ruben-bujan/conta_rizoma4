#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Generador de visualizaciones PERT/CPM: grafo de dependencias y diagrama de Gantt.

Lee los datos de actividades, prelaciones y hitos desde el archivo JSON de datos
sintéticos y genera dos archivos HTML auto-contenidos (SVG embebido, sin CDN):

  1. grafo_pert_edificio.html  - Red de dependencias con camino crítico resaltado
  2. gantt_pert_edificio.html  - Diagrama de Gantt con hitos y flechas de precedencia

Usa el motor CPM ya probado de conta-rizoma4 (dominio/servicios/programacion.py)
para calcular ES/EF/LS/LF, holguras y camino crítico.

Uso:
    python generar_visualizaciones_pert.py [--ruta-json <ruta>] [--directorio-salida <dir>]
"""

from __future__ import annotations

import argparse
import html
import json
import sys
from datetime import date, timedelta
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path
from typing import Optional

# Asegurar rutas de los proyectos para importar el motor CPM
sys.path.insert(0, "/home/ruben/MyProyecto/rizoma4")
sys.path.insert(0, "/home/ruben/MyProyecto/conta-rizoma4")

from conta_rizoma4.dominio.entidades.programacion import (
    ActividadProgramada as ActDominio,
    PrecedenciaActividad as PrecDominio,
    UnidadDuracion,
    TipoPrelacion,
)
from conta_rizoma4.dominio.servicios.programacion import (
    calcular_cpm,
    ErrorProgramacion,
)


# =============================================================================
# Utilidades
# =============================================================================

def tiempo_esperado_pert(o: Decimal, m: Decimal, p: Decimal) -> Decimal:
    """Tiempo esperado PERT: (O + 4M + P) / 6"""
    return ((o + Decimal("4") * m + p) / Decimal("6")).quantize(
        Decimal("0.01"), rounding=ROUND_HALF_UP
    )


def fecha_a_str(f: Optional[date]) -> str:
    return f.isoformat() if f else "-"


def esc(texto: str) -> str:
    return html.escape(str(texto))


def sumar_dias(fecha: date, dias: int) -> date:
    return fecha + timedelta(days=dias)


# =============================================================================
# Carga de datos desde JSON
# =============================================================================

def cargar_datos(ruta_json: Path) -> dict:
    with open(ruta_json, "r", encoding="utf-8") as f:
        return json.load(f)


def construir_actividades_y_prelaciones(datos: dict):
    """Construye listas de entidades de dominio a partir del JSON.
    Retorna (actividades, prelaciones, hitos, fecha_inicio_proyecto)."""
    actividades: list[ActDominio] = []
    for a in datos["actividades"]:
        te = tiempo_esperado_pert(
            Decimal(str(a["tiempo_optimista_horas"])),
            Decimal(str(a["tiempo_mas_probable_horas"])),
            Decimal(str(a["tiempo_pesimista_horas"])),
        )
        duracion_dias = int((te / Decimal("8")).quantize(Decimal("1"), rounding=ROUND_HALF_UP))
        actividades.append(
            ActDominio(
                actividad_id=a["actividad_id"],
                nombre=a["nombre"],
                tipo_actividad=a.get("tipo_actividad", "servicio"),
                subdominio_iae_codigo=a.get("subdominio_iae_codigo", "5"),
                duracion_horas=duracion_dias,
                duracion_unidad=UnidadDuracion.DIAS,
                fecha_inicio_plan=date.fromisoformat(a["fecha_inicio_plan"]) if a.get("fecha_inicio_plan") else None,
                estado=a.get("estado", "PLANIFICADA"),
                prioridad=a.get("prioridad", 0),
            )
        )

    prelaciones: list[PrecDominio] = []
    for p in datos["prelaciones"]:
        prelaciones.append(
            PrecDominio(
                prelacion_id=p["prelacion_id"],
                actividad_origen_id=p["actividad_origen_id"],
                actividad_destino_id=p["actividad_destino_id"],
                tipo_prelacion=p.get("tipo_prelacion", "FS"),
                retardo_horas=p.get("retardo_horas", 0),
                porcentaje_superposicion=p.get("porcentaje_superposicion", 0),
                obligatoria=p.get("obligatoria", True),
            )
        )

    hitos = datos.get("hitos", [])
    proyecto = datos.get("proyecto", {})
    fecha_inicio = date.fromisoformat(proyecto["fecha_inicio"]) if proyecto.get("fecha_inicio") else date(2025, 1, 6)

    return actividades, prelaciones, hitos, fecha_inicio, proyecto


# =============================================================================
# Generador de grafo de dependencias (SVG embebido en HTML)
# =============================================================================

def generar_grafo_html(
    actividades: list[ActDominio],
    prelaciones: list[PrecDominio],
    hitos: list[dict],
    cp_resultado,
    proyecto: dict,
) -> str:
    """Genera HTML con SVG del grafo de dependencias PERT."""
    # Posiciones manuales optimizadas para las 10 actividades del edificio
    posiciones: dict[str, tuple[int, int]] = {
        "ACT-001": (60, 80),
        "ACT-002": (330, 80),
        "ACT-003": (620, 80),
        "ACT-004": (860, 180),
        "ACT-005": (620, 280),
        "ACT-006": (620, 400),
        "ACT-007": (350, 300),
        "ACT-008": (130, 400),
        "ACT-009": (330, 500),
        "ACT-010": (540, 500),
    }
    tamanos: dict[str, tuple[int, int]] = {
        "ACT-001": (210, 70),
        "ACT-002": (210, 70),
        "ACT-003": (210, 70),
        "ACT-004": (200, 70),
        "ACT-005": (200, 70),
        "ACT-006": (200, 70),
        "ACT-007": (200, 70),
        "ACT-008": (190, 70),
        "ACT-009": (190, 70),
        "ACT-010": (190, 70),
    }

    act_por_id: dict[str, ActDominio] = {a.actividad_id: a for a in actividades}
    ids_criticos = {a.actividad_id for a in actividades if a.es_critico}

def calcular_layout_automatico(
    actividades: list[ActDominio],
    prelaciones: list[PrecDominio],
    ancho_nodo: int = 220,
    alto_nodo: int = 70,
    espacio_horizontal: int = 60,
    espacio_vertical: int = 130,
    margen_izquierdo: int = 80,
    margen_superior: int = 60,
) -> dict[str, dict]:
    """Calcula posiciones automáticas para cada nodo usando un layout en capas.

    Algoritmo simple de capas (topological layout):
    1. Asignar cada actividad a una capa basada en la distancia más larga
       desde un nodo raíz (nodos sin predecesores = capa 0).
    2. Dentro de cada capa, distribuir los nodos horizontalmente para evitar
       solapamientos.
    3. X = posición dentro de la capa, Y = capa * espacio_vertical.

    Retorna un dict: actividad_id -> {x, y, w, h, nivel}
    """
    act_por_id: dict[str, ActDominio] = {a.actividad_id: a for a in actividades}

    # Calcular grado de entrada y lista de sucesores
    grado_entrada: dict[str, int] = {aid: 0 for aid in act_por_id}
    sucesores: dict[str, list[str]] = {aid: [] for aid in act_por_id}
    for p in prelaciones:
        grado_entrada[p.actividad_destino_id] += 1
        sucesores[p.actividad_origen_id].append(p.actividad_destino_id)

    # Asignar capa (nivel) usando BFS desde nodos raíz
    capa: dict[str, int] = {}
    cola: list[str] = [aid for aid, g in grado_entrada.items() if g == 0]
    for aid in cola:
        capa[aid] = 0

    cola_idx = 0
    while cola_idx < len(cola):
        actual = cola[cola_idx]
        cola_idx += 1
        for siguiente in sucesores[actual]:
            nueva_capa = capa[actual] + 1
            if siguiente not in capa or capa[siguiente] < nueva_capa:
                capa[siguiente] = nueva_capa
            grado_entrada[siguiente] -= 1
            if grado_entrada[siguiente] == 0:
                cola.append(siguiente)

    # Agrupar nodos por capa
    nodos_por_capa: dict[int, list[str]] = {}
    for aid, nivel in capa.items():
        nodos_por_capa.setdefault(nivel, []).append(aid)

    # Asignar posición X dentro de cada capa (distribuir uniformemente)
    posiciones: dict[str, dict] = {}
    max_capa = max(capa.values()) if capa else 0

    for nivel in range(max_capa + 1):
        nodos_en_capa = nodos_por_capa.get(nivel, [])
        cantidad = len(nodos_en_capa)
        if cantidad == 0:
            continue

        # Ancho disponible para esta capa
        ancho_disponible = 940  # ancho útil del SVG (1100 - márgenes)
        espacio_entre_nodos = ancho_disponible / max(1, cantidad + 1)

        for i, aid in enumerate(nodos_en_capa):
            x = margen_izquierdo + (i + 1) * espacio_entre_nodos - ancho_nodo / 2
            y = margen_superior + nivel * espacio_vertical
            posiciones[aid] = {
                "x": max(60, min(x, 940 - ancho_nodo)),  # mantener dentro del SVG
                "y": y,
                "w": ancho_nodo,
                "h": alto_nodo,
                "nivel": nivel,
            }

    return posiciones


def generar_grafo_html(
    actividades: list[ActDominio],
    prelaciones: list[PrecDominio],
    hitos: list[dict],
    cp_resultado,
    proyecto: dict,
) -> str:
    """Genera HTML con SVG del grafo de dependencias PERT."""
    # Calcular posiciones automáticas (layout en capas)
    posiciones = calcular_layout_automatico(actividades, prelaciones)

    act_por_id: dict[str, ActDominio] = {a.actividad_id: a for a in actividades}
    ids_criticos = {a.actividad_id for a in actividades if a.es_critico}

    # Nodos SVG
    nodos_svg = []
    for act in actividades:
        aid = act.actividad_id
        pos = posiciones.get(aid, {"x": 60, "y": 80, "w": 180, "h": 70})
        x = pos["x"]
        y = pos["y"]
        w = pos["w"]
        h = pos["h"]
        es_critico = act.es_critico
        clase = "critical" if es_critico else "normal"
        color_borde = "#dc2626" if es_critico else "#94a3b8"
        color_fondo = "#fef2f2" if es_critico else "#f1f5f9"
        color_texto = "#991b1b" if es_critico else "#334155"

        nodos_svg.append(f"""    <g class="{clase}">
      <rect x="{x}" y="{y}" width="{w}" height="{h}" rx="6" ry="6"
            fill="{color_fondo}" stroke="{color_borde}"
            stroke-width="{'3' if es_critico else '2'}"/>
      <text x="{x + w/2}" y="{y + 22}" text-anchor="middle"
            font-size="14" font-weight="700" fill="{color_texto}">{esc(aid)}</text>
      <text x="{x + w/2}" y="{y + 42}" text-anchor="middle"
            font-size="12" fill="{color_texto}">{esc(act.nombre)}</text>
      <text x="{x + w/2}" y="{y + 57}" text-anchor="middle"
            font-size="11" class="duration">{act.duracion_dias} días · {'Crítico' if es_critico else 'Holgura'}</text>
    </g>""")

    # Flechas (prelaciones)
    lineas_flecha = []
    for p in prelaciones:
        oid = p.actividad_origen_id
        did = p.actividad_destino_id
        if oid not in posiciones or did not in posiciones:
            continue

        pos_o = posiciones[oid]
        pos_d = posiciones[did]

        x1 = pos_o["x"] + pos_o["w"]
        y1 = pos_o["y"] + pos_o["h"] / 2
        x2 = pos_d["x"]
        y2 = pos_d["y"] + pos_d["h"] / 2

        es_crit_flecha = oid in ids_criticos and did in ids_criticos
        color_flecha = "#dc2626" if es_crit_flecha else "#475569"
        marker = "#arrowhead-crit" if es_crit_flecha else "#arrowhead"

        # Evitar backslash dentro de f-string: construir clase como variable
        clase_flecha = "critical" if es_crit_flecha else "normal"

        if abs(x2 - x1) > 60:
            cx = (x1 + x2) / 2
            cy = (y1 + y2) / 2
            d = f"M {x1:.0f} {y1:.0f} Q {cx:.0f} {cy:.0f} {x2:.0f} {y2:.0f}"
        else:
            d = f"M {x1:.0f} {y1:.0f} L {x2:.0f} {y2:.0f}"

        # Construir el path sin backslashes dentro de f-string
        stroke_width = "2.5" if es_crit_flecha else "2"
        path_line = (
            f'  <path class="arrow {clase_flecha}" d="{d}" '
            f'stroke="{color_flecha}" stroke-width="{stroke_width}" '
            f'fill="none" marker-end="url({marker})" />'
        )
        lineas_flecha.append(path_line)

    # Calcular estadísticas
    actividades_criticas = [a.actividad_id for a in actividades if a.es_critico]
    fecha_fin_proyecto = max((r.fecha_fin_temprano for r in cp_resultado.actividades if r.fecha_fin_temprano), default=None)
    duracion_total = cp_resultado.duracion_total_proyecto_horas

    # Construir HTML completo usando concatenación para evitar backslashes en f-strings
    estilo_grafo = (
        "  * { box-sizing: border-box; margin: 0; padding: 0; }\n"
        "  body { font-family: 'Segoe UI', system-ui, -apple-system, sans-serif; background: #f8fafc; color: #1e293b; padding: 24px; }\n"
        "  h1 { font-size: 22px; margin-bottom: 8px; color: #0f172a; }\n"
        "  .subtitle { font-size: 14px; color: #64748b; margin-bottom: 24px; }\n"
        "  svg { width: 100%; max-width: 1100px; height: 720px; background: #ffffff; border-radius: 12px; border: 1px solid #e2e8f0; overflow: visible; display: block; margin: 0 auto; }\n"
        "  .critical text { fill: #991b1b; font-weight: 700; }\n"
        "  .normal text { fill: #334155; font-weight: 600; }\n"
        "  .duration { font-size: 11px; fill: #64748b; }\n"
        "  .arrow { fill: none; stroke-width: 2; }\n"
        "  .legend { margin-top: 20px; display: flex; gap: 20px; justify-content: center; flex-wrap: wrap; }\n"
        "  .legend-item { display: flex; align-items: center; gap: 6px; font-size: 13px; color: #475569; }\n"
        "  .legend-dot { width: 12px; height: 12px; border-radius: 3px; border: 1px solid #cbd5e1; }\n"
        "  .crit-dot { background: #fef2f2; border-color: #ef4444; }\n"
        "  .norm-dot { background: #f1f5f9; border-color: #94a3b8; }\n"
        "  .stats { margin-top: 16px; background: #ffffff; border: 1px solid #e2e8f0; border-radius: 10px; padding: 16px; max-width: 1100px; margin-left: auto; margin-right: auto; }\n"
        "  .stats-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(200px, 1fr)); gap: 12px; }\n"
        "  .stat-card { background: #f8fafc; border: 1px solid #e2e8f0; border-radius: 8px; padding: 12px; }\n"
        "  .stat-value { font-size: 18px; font-weight: 700; color: #0f172a; }\n"
        "  .stat-label { font-size: 12px; color: #64748b; margin-top: 4px; }\n"
    )

    html_partes = [
        "<!DOCTYPE html>",
        "<html lang=\"es\">",
        "<head>",
        "<meta charset=\"UTF-8\">",
        "<title>PERT - Grafo de Dependencias del Proyecto</title>",
        "<style>",
        estilo_grafo,
        "</style>",
        "</head>",
        "<body>",
        "<h1>PERT — Grafo de Dependencias del Proyecto</h1>",
        f"<p class=\"subtitle\">{esc(proyecto.get('nombre', 'Proyecto'))} · Camino Crítico resaltado</p>",
        "<svg viewBox=\"0 0 1100 700\" xmlns=\"http://www.w3.org/2000/svg\">",
        "  <defs>",
        "    <marker id=\"arrowhead\" markerWidth=\"10\" markerHeight=\"7\" refX=\"9\" refY=\"3.5\" orient=\"auto\">",
        "      <polygon points=\"0 0, 10 3.5, 0 7\" fill=\"#475569\" />",
        "    </marker>",
        "    <marker id=\"arrowhead-crit\" markerWidth=\"10\" markerHeight=\"7\" refX=\"9\" refY=\"3.5\" orient=\"auto\">",
        "      <polygon points=\"0 0, 10 3.5, 0 7\" fill=\"#dc2626\" />",
        "    </marker>",
        "  </defs>",
        "".join(nodos_svg),
        "".join(lineas_flecha),
        "</svg>",
        '<div class="legend">',
        '  <div class="legend-item"><div class="legend-dot crit-dot"></div><span>Actividad crítica (camino crítico)</span></div>',
        '  <div class="legend-item"><div class="legend-dot norm-dot"></div><span>Actividad no crítica (con holgura)</span></div>',
        "</div>",
        '<div class="stats">',
        "  <div class=\"stats-grid\">",
        f'    <div class="stat-card"><div class="stat-value">{len(actividades)}</div><div class="stat-label">Actividades programadas</div></div>',
        f'    <div class="stat-card"><div class="stat-value">{len(prelaciones)}</div><div class="stat-label">Precedencias (flechas)</div></div>',
        f'    <div class="stat-card"><div class="stat-value">{len(actividades_criticas)}</div><div class="stat-label">Actividades críticas</div></div>',
        f'    <div class="stat-card"><div class="stat-value">{len(actividades) - len(actividades_criticas)}</div><div class="stat-label">Con holgura</div></div>',
        f'    <div class="stat-card"><div class="stat-value">{duracion_total} h</div><div class="stat-label">Duración crítica total</div></div>',
        f'    <div class="stat-card"><div class="stat-value">{fecha_a_str(fecha_fin_proyecto)}</div><div class="stat-label">Fecha fin prevista</div></div>',
        "  </div>",
        "</div>",
        "</body>",
        "</html>",
    ]
    return "\n".join(html_partes)


# =============================================================================
# Generador de diagrama de Gantt (SVG embebido en HTML)
# =============================================================================

def generar_gantt_html(
    actividades: list[ActDominio],
    prelaciones: list[PrecDominio],
    hitos: list[dict],
    cp_resultado,
    proyecto: dict,
) -> str:
    """Genera HTML con SVG del diagrama de Gantt."""
    fecha_inicio = date.fromisoformat(proyecto["fecha_inicio"]) if proyecto.get("fecha_inicio") else date(2025, 1, 6)
    fechas_fin = [r.fecha_fin_temprano for r in cp_resultado.actividades if r.fecha_fin_temprano]
    fecha_fin_proyecto = max(fechas_fin) if fechas_fin else fecha_inicio

    dias_totales = (fecha_fin_proyecto - fecha_inicio).days + 1
    x_inicio_px = 120
    x_fin_px = 1050
    ancho_px = x_fin_px - x_inicio_px
    px_por_dia = ancho_px / max(1, dias_totales)

    def x_para_fecha(f: date) -> float:
        return x_inicio_px + (f - fecha_inicio).days * px_por_dia

    y_inicio = 110
    espacio_fila = 44
    alto_barra = 30

    act_por_id: dict[str, ActDominio] = {a.actividad_id: a for a in actividades}
    res_por_id: dict[str, object] = {r.actividad_id: r for r in cp_resultado.actividades}
    ids_criticos = {a.actividad_id for a in actividades if a.es_critico}

    # Etiquetas de meses
    meses_nombres = ["Ene", "Feb", "Mar", "Abr", "May", "Jun", "Jul", "Ago", "Sep", "Oct", "Nov", "Dic"]
    lineas_grid = []
    etiquetas_mes = []
    etiquetas_anio = []
    mes_actual = fecha_inicio.replace(day=1)
    while mes_actual <= fecha_fin_proyecto:
        x_mes_calc = x_inicio_px + (mes_actual - fecha_inicio).days * px_por_dia
        if x_mes_calc > x_fin_px:
            break
        lineas_grid.append(f'  <line class="grid-line" x1="{x_mes_calc:.0f}" y1="60" x2="{x_mes_calc:.0f}" y2="560" />')
        etiquetas_mes.append(f'  <text x="{x_mes_calc:.0f}" y="42" class="month-label" text-anchor="middle">{meses_nombres[mes_actual.month - 1]}</text>')
        if mes_actual.month == 1:
            etiquetas_anio.append(f'  <text x="{x_mes_calc:.0f}" y="25" class="year-label" text-anchor="middle">{mes_actual.year}</text>')
        if mes_actual.month == 12:
            mes_actual = mes_actual.replace(year=mes_actual.year + 1, month=1)
        else:
            mes_actual = mes_actual.replace(month=mes_actual.month + 1)

    lineas_grid.append(f'  <line class="axis-line" x1="{x_inicio_px}" y1="60" x2="{x_fin_px}" y2="60" />')

    # Filas de actividades
    filas_svg = []
    for i, act in enumerate(actividades):
        y = y_inicio + i * espacio_fila
        aid = act.actividad_id
        res = res_por_id.get(aid)
        es_critico = act.es_critico

        fi = res.fecha_inicio_temprano if res and res.fecha_inicio_temprano else fecha_inicio
        ff = res.fecha_fin_temprano if res and res.fecha_fin_temprano else fecha_inicio
        x1 = x_para_fecha(fi)
        x2 = x_para_fecha(ff)
        ancho = max(4, x2 - x1)

        clase_barra = "critical" if es_critico else "normal"
        filas_svg.append(f"""    <rect class="bar {clase_barra}" x="{x1:.0f}" y="{y - alto_barra/2:.0f}" width="{ancho:.0f}" height="{alto_barra}" />
      <text x="100" y="{y + 4:.0f}" class="row-label">{esc(aid)} {esc(act.nombre)}</text>""")

    # Hitos
    hitos_svg = []
    act_ids = [a.actividad_id for a in actividades]
    for h in hitos:
        aid = h.get("actividad_id")
        if not aid:
            continue
        res = res_por_id.get(aid)
        f = res.fecha_fin_temprano if res and res.fecha_fin_temprano else fecha_inicio
        x = x_para_fecha(f)
        y = y_inicio + act_ids.index(aid) * espacio_fila
        hitos_svg.append(f"""    <path class="milestone" d="M {x} {y - 6} L {x + 6} {y} L {x} {y + 6} L {x - 6} {y} Z" />""")

    # Dependencias
    dep_svg = []
    for p in prelaciones:
        oid = p.actividad_origen_id
        did = p.actividad_destino_id
        if oid not in act_por_id or did not in act_por_id:
            continue
        res_o = res_por_id.get(oid)
        res_d = res_por_id.get(did)
        f_o = res_o.fecha_fin_temprano if res_o and res_o.fecha_fin_temprano else fecha_inicio
        f_d = res_d.fecha_inicio_temprano if res_d and res_d.fecha_inicio_temprano else fecha_inicio
        x1 = x_para_fecha(f_o)
        y_o = y_inicio + act_ids.index(oid) * espacio_fila
        x2 = x_para_fecha(f_d)
        y_d = y_inicio + act_ids.index(did) * espacio_fila
        es_crit_flecha = oid in ids_criticos and did in ids_criticos
        color = "#dc2626" if es_crit_flecha else "#cbd5e1"
        marker = "#dep-arrow-crit" if es_crit_flecha else "#dep-arrow"
        clase_dep = "critical" if es_crit_flecha else "normal"
        cx = (x1 + x2) / 2
        cy = (y_o + y_d) / 2
        dep_svg.append(f'  <path class="dep_line {clase_dep}" d="M {x1:.0f} {y_o:.0f} Q {cx:.0f} {cy:.0f} {x2:.0f} {y_d:.0f}" stroke="{color}" stroke-width="1.5" fill="none" marker-end="url({marker})" />')

    # Construir HTML usando concatenación
    estilo_gantt = (
        "  * { box-sizing: border-box; margin: 0; padding: 0; }\n"
        "  body { font-family: 'Segoe UI', system-ui, -apple-system, sans-serif; background: #f8fafc; color: #1e293b; padding: 24px; }\n"
        "  h1 { font-size: 22px; margin-bottom: 8px; color: #0f172a; }\n"
        "  .subtitle { font-size: 14px; color: #64748b; margin-bottom: 24px; }\n"
        "  .gantt-container { max-width: 1100px; margin: 0 auto; background: #ffffff; border-radius: 12px; border: 1px solid #e2e8f0; overflow: hidden; display: block; }\n"
        "  svg { width: 100%; height: 620px; background: #ffffff; display: block; }\n"
        "  .axis-line { stroke: #94a3b8; stroke-width: 1; }\n"
        "  .grid-line { stroke: #f1f5f9; stroke-width: 1; }\n"
        "  .month-label { font-size: 11px; fill: #64748b; text-anchor: middle; }\n"
        "  .year-label { font-size: 12px; font-weight: 700; fill: #475569; text-anchor: middle; }\n"
        "  .row-label { font-size: 13px; fill: #334155; font-weight: 600; text-anchor: end; dominant-baseline: middle; }\n"
        "  .bar { rx: 4; ry: 4; }\n"
        "  .bar.critical { fill: #ef4444; }\n"
        "  .bar.normal { fill: #94a3b8; }\n"
        "  .milestone { fill: #f59e0b; stroke: #b45309; stroke-width: 1.5; }\n"
        "  .dep-line { fill: none; stroke: #cbd5e1; stroke-width: 1.5; stroke-dasharray: 4 2; marker-end: url(#dep-arrow); }\n"
        "  .dep-line.critical { stroke: #dc2626; stroke-dasharray: 6 3; }\n"
        "  .legend { margin-top: 16px; display: flex; gap: 18px; justify-content: center; flex-wrap: wrap; }\n"
        "  .legend-item { display: flex; align-items: center; gap: 7px; font-size: 13px; color: #475569; }\n"
        "  .legend-box { width: 14px; height: 14px; border-radius: 3px; border: 1px solid #cbd5e1; }\n"
        "  .stats { margin-top: 16px; background: #ffffff; border: 1px solid #e2e8f0; border-radius: 10px; padding: 16px; max-width: 1100px; margin-left: auto; margin-right: auto; }\n"
        "  .stats-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(180px, 1fr)); gap: 12px; }\n"
        "  .stat-card { background: #f8fafc; border: 1px solid #e2e8f0; border-radius: 8px; padding: 12px; }\n"
        "  .stat-value { font-size: 18px; font-weight: 700; color: #0f172a; }\n"
        "  .stat-label { font-size: 12px; color: #64748b; margin-top: 4px; }\n"
    )

    html_partes = [
        "<!DOCTYPE html>",
        "<html lang=\"es\">",
        "<head>",
        "<meta charset=\"UTF-8\">",
        "<title>PERT - Diagrama de Gantt del Proyecto</title>",
        "<style>",
        estilo_gantt,
        "</style>",
        "</head>",
        "<body>",
        "<h1>PERT — Diagrama de Gantt</h1>",
        f"<p class=\"subtitle\">{esc(proyecto.get('nombre', 'Proyecto'))} · Cronograma con camino crítico y hitos</p>",
        '<div class="gantt-container">',
        "  <svg viewBox=\"0 0 1100 620\" xmlns=\"http://www.w3.org/2000/svg\">",
        "    <defs>",
        "      <marker id=\"dep-arrow\" markerWidth=\"8\" markerHeight=\"6\" refX=\"7\" refY=\"3\" orient=\"auto\">",
        "        <polygon points=\"0 0, 8 3, 0 6\" fill=\"#94a3b8\" />",
        "      </marker>",
        "      <marker id=\"dep-arrow-crit\" markerWidth=\"8\" markerHeight=\"6\" refX=\"7\" refY=\"3\" orient=\"auto\">",
        "        <polygon points=\"0 0, 8 3, 0 6\" fill=\"#dc2626\" />",
        "      </marker>",
        "    </defs>",
        f'    <text x="{x_inicio_px}" y="25" class="year-label" text-anchor="middle">{fecha_inicio.year}</text>',
        f'    <text x="{x_fin_px}" y="25" class="year-label" text-anchor="middle">{fecha_fin_proyecto.year}</text>',
        "".join(etiquetas_anio),
        "".join(etiquetas_mes),
        "".join(lineas_grid),
        "".join(filas_svg),
        "".join(hitos_svg),
        "".join(dep_svg),
        "  </svg>",
        "</div>",
        '<div class="legend">',
        '  <div class="legend-item"><div class="legend-box" style="background:#ef4444;border-color:#dc2626"></div><span>Actividad crítica</span></div>',
        '  <div class="legend-item"><div class="legend-box" style="background:#94a3b8;border-color:#64748b"></div><span>Actividad no crítica</span></div>',
        '  <div class="legend-item"><span style="font-size:14px">◆</span> <span>Hito</span></div>',
        '  <div class="legend-item"><span style="font-size:10px;color:#dc2626">━━━━</span> <span>Dependencia crítica</span></div>',
        '  <div class="legend-item"><span style="font-size:10px;color:#cbd5e1">- - - -</span> <span>Dependencia no crítica</span></div>',
        "</div>",
        '<div class="stats">',
        "  <div class=\"stats-grid\">",
        f'    <div class="stat-card"><div class="stat-value">{len(actividades)}</div><div class="stat-label">Actividades</div></div>',
        f'    <div class="stat-card"><div class="stat-value">{sum(a.duracion_dias for a in actividades if a.es_critico)} d</div><div class="stat-label">Duración crítica total</div></div>',
        f'    <div class="stat-card"><div class="stat-value">{fecha_a_str(fecha_fin_proyecto)}</div><div class="stat-label">Fecha fin prevista</div></div>',
        f'    <div class="stat-card"><div class="stat-value">{sum(1 for a in actividades if not a.es_critico)}</div><div class="stat-label">Con holgura</div></div>',
        f'    <div class="stat-card"><div class="stat-value">{fecha_a_str(fecha_inicio)}</div><div class="stat-label">Fecha inicio</div></div>',
        f'    <div class="stat-card"><div class="stat-value">~{(fecha_fin_proyecto - fecha_inicio).days // 30} meses</div><div class="stat-label">Duración calendario</div></div>',
        "  </div>",
        "</div>",
        "</body>",
        "</html>",
    ]
    return "\n".join(html_partes)


# =============================================================================
# Main
# =============================================================================

def main():
    parser = argparse.ArgumentParser(
        description="Genera visualizaciones PERT/CPM (grafo de dependencias y Gantt)"
    )
    parser.add_argument(
        "--ruta-json",
        type=str,
        default="/home/ruben/MyProyecto/conta-rizoma4/tests/testdata/datos_sinteticos_pert_edificio.json",
        help="Ruta al archivo JSON con datos sintéticos",
    )
    parser.add_argument(
        "--directorio-salida",
        type=str,
        default="/home/ruben/MyProyecto/conta-rizoma4/tests/testdata",
        help="Directorio donde guardar los archivos HTML generados",
    )
    args = parser.parse_args()

    ruta_json = Path(args.ruta_json)
    if not ruta_json.exists():
        print(f"ERROR: No se encontró el archivo: {ruta_json}")
        return 1

    datos = cargar_datos(ruta_json)
    actividades, prelaciones, hitos, fecha_inicio, proyecto = construir_actividades_y_prelaciones(datos)

    # Calcular CPM con el motor probado
    try:
        cp_resultado = calcular_cpm(actividades, prelaciones, fecha_inicio)
    except ErrorProgramacion as exc:
        print(f"ERROR calculando CPM: {exc}")
        return 1

    # Marcar crítico en las entidades
    for a in actividades:
        res = next((r for r in cp_resultado.actividades if r.actividad_id == a.actividad_id), None)
        if res:
            a.es_critico = res.es_critico
            a.holgura_total = res.holgura_total_horas
            a.holgura_libre = res.holgura_libre_horas
            a.fecha_inicio_temprano = res.fecha_inicio_temprano
            a.fecha_fin_temprano = res.fecha_fin_temprano
            a.fecha_inicio_tardio = res.fecha_inicio_tardio
            a.fecha_fin_tardia = res.fecha_fin_tardia

    # Generar HTML
    salida = Path(args.directorio_salida)
    salida.mkdir(parents=True, exist_ok=True)

    grafo_html = generar_grafo_html(actividades, prelaciones, hitos, cp_resultado, proyecto)
    grafo_path = salida / "grafo_pert_edificio.html"
    grafo_path.write_text(grafo_html, encoding="utf-8")
    print(f"Grafo generado: {grafo_path}")

    gantt_html = generar_gantt_html(actividades, prelaciones, hitos, cp_resultado, proyecto)
    gantt_path = salida / "gantt_pert_edificio.html"
    gantt_path.write_text(gantt_html, encoding="utf-8")
    print(f"Gantt generado: {gantt_path}")

    # Resumen
    criticos = [a.actividad_id for a in actividades if a.es_critico]
    fecha_fin = max((r.fecha_fin_temprano for r in cp_resultado.actividades if r.fecha_fin_temprano), default=None)
    print(f"\n=== RESUMEN ===")
    print(f"Proyecto: {proyecto.get('nombre', '(sin nombre)')}")
    print(f"Actividades: {len(actividades)}")
    print(f"Prelaciones: {len(prelaciones)}")
    print(f"Hitos: {len(hitos)}")
    print(f"Actividades críticas: {criticos}")
    print(f"Duración total: {cp_resultado.duracion_total_proyecto_horas} horas")
    print(f"Fecha fin prevista: {fecha_a_str(fecha_fin)}")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
