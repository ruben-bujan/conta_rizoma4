# -*- coding: utf-8 -*-
"""
Script de carga de datos sintéticos para pruebas de PERT/CPM.
=============================================================

Carga el archivo testdata/datos_sinteticos_pert_edificio.json en el sistema:
  1. Actividades programadas (con duraciones PERT: optimista, más probable, pesimista)
  2. Prelaciones entre actividades
  3. Hitos / puntos obligados de paso
  4. Ejecuta el cálculo de camino crítico

Uso:
    python cargar_datos_pert.py [--ruta-json <ruta>] [--calcular-cpm]

Requiere:
    - PYTHONPATH con rizoma4 y conta-rizoma4
    - Base de datos PostgreSQL configurada (CONTA_PG_* variables de entorno)
"""

from __future__ import annotations

import argparse
import json
import sys
from datetime import date
from decimal import Decimal
from pathlib import Path
from typing import Optional

# Asegurar rutas de los proyectos
sys.path.insert(0, "/home/ruben/MyProyecto/rizoma4")
sys.path.insert(0, "/home/ruben/MyProyecto/conta-rizoma4")

from conta_rizoma4.custodia.modelo import (
    ActividadProgramadaCustodia, PrecedenciaActividadCustodia, HitoCustodia,
)
from conta_rizoma4.custodia.repositorios import (
    RepositorioActividadProgramada, RepositorioPrecedenciaActividad, RepositorioHito,
)
from conta_rizoma4.dominio.servicios.programacion import (
    calcular_cpm,
    ErrorProgramacion,
)
from conta_rizoma4.dominio.entidades.programacion import (
    ActividadProgramada as ActDominio,
    PrecedenciaActividad as PrecDominio,
    UnidadDuracion,
    TipoPrelacion,
)


def _parse_fecha(valor: Optional[str]) -> Optional[date]:
    if not valor:
        return None
    return date.fromisoformat(valor)


def cargar_datos(ruta_json: Path, calcular_cpm_flag: bool = True) -> dict:
    with open(ruta_json, "r", encoding="utf-8") as f:
        datos = json.load(f)

    proyecto = datos.get("proyecto", {})
    print(f"Proyecto: {proyecto.get('nombre', '(sin nombre)')}")
    print(f"Descripción: {proyecto.get('descripcion', '')}")

    # 1. Cargar actividades
    actividades_data = datos.get("actividades", [])
    repo_act = RepositorioActividadProgramada()
    actividades_cargadas = []

    for a in actividades_data:
        act = ActividadProgramadaCustodia(
            actividad_id=a["actividad_id"],
            nombre=a["nombre"],
            tipo_actividad=a.get("tipo_actividad", "servicio"),
            subdominio_iae_codigo=a.get("subdominio_iae_codigo", "0"),
            duracion_horas=a.get("duracion_horas"),
            duracion_unidad=a.get("duracion_unidad", "DIAS"),
            fecha_inicio_plan=_parse_fecha(a.get("fecha_inicio_plan")),
            fecha_fin_plan=_parse_fecha(a.get("fecha_fin_plan")),
            fecha_inicio_real=_parse_fecha(a.get("fecha_inicio_real")),
            fecha_fin_real=_parse_fecha(a.get("fecha_fin_real")),
            estado=a.get("estado", "PLANIFICADA"),
            prioridad=a.get("prioridad", 0),
            observaciones=a.get("observaciones", ""),
        )
        repo_act.crear(act)
        actividades_cargadas.append(act)
        print(f"  + Actividad: {a['actividad_id']} - {a['nombre']} ({a.get('duracion_horas')} {a.get('duracion_unidad', 'DIAS')})")

    # 2. Cargar prelaciones
    prelaciones_data = datos.get("prelaciones", [])
    repo_prec = RepositorioPrecedenciaActividad()
    prelaciones_cargadas = []

    for p in prelaciones_data:
        prec = PrecedenciaActividadCustodia(
            prelacion_id=p["prelacion_id"],
            actividad_origen_id=p["actividad_origen_id"],
            actividad_destino_id=p["actividad_destino_id"],
            tipo_prelacion=p.get("tipo_prelacion", "FS"),
            retardo_horas=p.get("retardo_horas", 0),
            porcentaje_superposicion=p.get("porcentaje_superposicion", 0),
            obligatoria=p.get("obligatoria", True),
        )
        repo_prec.crear(prec)
        prelaciones_cargadas.append(prec)
        print(f"  + Prelación: {p['prelacion_id']} - {p['actividad_origen_id']} -> {p['actividad_destino_id']} ({p.get('tipo_prelacion', 'FS')})")

    # 3. Cargar hitos
    hitos_data = datos.get("hitos", [])
    repo_hito = RepositorioHito()
    hitos_cargados = []

    for h in hitos_data:
        hito = HitoCustodia(
            hito_id=h["hito_id"],
            nombre=h["nombre"],
            actividad_id=h.get("actividad_id"),
            tipo=h.get("tipo", "REVISION"),
            fecha_planificada=_parse_fecha(h.get("fecha_planificada")),
            fecha_real=_parse_fecha(h.get("fecha_real")),
            critico=h.get("critico", False),
        )
        repo_hito.crear(hito)
        hitos_cargados.append(hito)
        print(f"  + Hito: {h['hito_id']} - {h['nombre']} ({h.get('tipo', 'REVISION')})")

    # 4. Calcular CPM si se solicita
    resultado_cpm = None
    if calcular_cpm_flag:
        print("\n--- Calculando camino crítico ---")
        act_map: dict[str, dict] = {}
        actividades_dominio: list[ActDominio] = []
        for a in actividades_cargadas:
            actividades_dominio.append(
                ActDominio(
                    actividad_id=a.actividad_id,
                    nombre=a.nombre,
                    tipo_actividad=a.tipo_actividad,
                    subdominio_iae_codigo=a.subdominio_iae_codigo,
                    duracion_horas=a.duracion_horas,
                    duracion_unidad=a.duracion_unidad,
                    fecha_inicio_plan=a.fecha_inicio_plan,
                    fecha_fin_plan=a.fecha_fin_plan,
                    fecha_inicio_real=a.fecha_inicio_real,
                    fecha_fin_real=a.fecha_fin_real,
                    estado=a.estado,
                    prioridad=a.prioridad,
                )
            )
            act_map[a.actividad_id] = a

        prelaciones_dominio: list[PrecDominio] = []
        vistos = set()
        for p in prelaciones_cargadas:
            if p.prelacion_id not in vistos:
                vistos.add(p.prelacion_id)
                prelaciones_dominio.append(
                    PrecDominio(
                        prelacion_id=p.prelacion_id,
                        actividad_origen_id=p.actividad_origen_id,
                        actividad_destino_id=p.actividad_destino_id,
                        tipo_prelacion=p.tipo_prelacion,
                        retardo_horas=p.retardo_horas,
                        porcentaje_superposicion=p.porcentaje_superposicion,
                        obligatoria=p.obligatoria,
                    )
                )

        fecha_inicio_proyecto = _parse_fecha(proyecto.get("fecha_inicio"))

        try:
            resultado_cpm = calcular_cpm(
                actividades_dominio,
                prelaciones_dominio,
                fecha_inicio_proyecto,
            )
            print(f"  Actividades críticas: {resultado_cpm.actividades_criticas}")
            print(f"  Duración total del proyecto: {resultado_cpm.duracion_total_proyecto_horas} horas")
            print(f"  Fecha fin proyecto (temprano): {resultado_cpm.fecha_fin_proyecto_temprano}")
            print(f"  Ciclos detectados: {resultado_cpm.ciclos_detectados}")

            # Persistir resultados calculados
            for res in resultado_cpm.actividades:
                act_d = repo_act.obtener(res.actividad_id)
                if act_d:
                    from conta_rizoma4.custodia.modelo import ActividadProgramadaCustodia as ActCustodia
                    act_act = ActCustodia(
                        actividad_id=res.actividad_id,
                        nombre=act_d["nombre"],
                        tipo_actividad=act_d["tipo_actividad"],
                        subdominio_iae_codigo=act_d["subdominio_iae_codigo"],
                        duracion_horas=act_d["duracion_horas"],
                        duracion_unidad=act_d["duracion_unidad"],
                        fecha_inicio_plan=act_d["fecha_inicio_plan"],
                        fecha_fin_plan=act_d["fecha_fin_plan"],
                        fecha_inicio_real=act_d["fecha_inicio_real"],
                        fecha_fin_real=act_d["fecha_fin_real"],
                        estado=act_d["estado"],
                        prioridad=act_d["prioridad"] or 0,
                        es_critico=res.es_critico,
                        holgura_total=res.holgura_total_horas,
                        holgura_libre=res.holgura_libre_horas,
                        fecha_inicio_temprano=res.fecha_inicio_temprano,
                        fecha_fin_temprano=res.fecha_fin_temprano,
                        fecha_inicio_tardio=res.fecha_inicio_tardio,
                        fecha_fin_tardia=res.fecha_fin_tardia,
                        observaciones=act_d.get("observaciones") or "",
                    )
                    repo_act.actualizar(act_act)

        except ErrorProgramacion as exc:
            print(f"  ERROR calculando CPM: {exc}")

    return {
        "proyecto": proyecto,
        "actividades_cargadas": len(actividades_cargadas),
        "prelaciones_cargadas": len(prelaciones_cargadas),
        "hitos_cargados": len(hitos_cargados),
        "resultado_cpm": resultado_cpm,
    }


def main():
    parser = argparse.ArgumentParser(
        description="Carga datos sintéticos para pruebas de PERT/CPM"
    )
    parser.add_argument(
        "--ruta-json",
        type=str,
        default="/home/ruben/MyProyecto/conta-rizoma4/tests/testdata/datos_sinteticos_pert_edificio.json",
        help="Ruta al archivo JSON con datos sintéticos",
    )
    parser.add_argument(
        "--no-cpm",
        action="store_true",
        help="No ejecutar el cálculo de camino crítico",
    )
    args = parser.parse_args()

    ruta = Path(args.ruta_json)
    if not ruta.exists():
        print(f"ERROR: No se encontró el archivo: {ruta}")
        sys.exit(1)

    resultado = cargar_datos(ruta, calcular_cpm_flag=not args.no_cpm)

    print("\n=== RESUMEN ===")
    print(f"Actividades cargadas: {resultado['actividades_cargadas']}")
    print(f"Prelaciones cargadas: {resultado['prelaciones_cargadas']}")
    print(f"Hitos cargados: {resultado['hitos_cargados']}")
    if resultado["resultado_cpm"]:
        rc = resultado["resultado_cpm"]
        print(f"Actividades críticas: {rc.actividades_criticas}")
        print(f"Duración total: {rc.duracion_total_proyecto_horas} horas")


if __name__ == "__main__":
    main()
