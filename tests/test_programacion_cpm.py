# -*- coding: utf-8 -*-
"""
Tests de programación por camino crítico (CPM/PERT).
===================================================

Verifica el motor de cálculo (forward/backward pass, holguras,
camino crítico) y la integración con el flujo existente de
actividad → partida → medición → certificado.
"""
from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from conta_rizoma4.dominio.entidades.programacion import (
    ActividadProgramada,
    PrecedenciaActividad,
    Hito,
    ResultadoCalculoCPM,
    UnidadDuracion,
    TipoPrelacion,
)
from conta_rizoma4.dominio.servicios.programacion import (
    calcular_cpm,
    ErrorProgramacion,
)


# =============================================================================
# Caso básico: cadena lineal A → B → C
# =============================================================================


def _crear_actividad(actividad_id: str, duracion_dias: int, nombre: str | None = None) -> ActividadProgramada:
    return ActividadProgramada(
        actividad_id=actividad_id,
        nombre=nombre or f"Actividad {actividad_id}",
        tipo_actividad="servicio",
        subdominio_iae_codigo="0",
        duracion_horas=duracion_dias,
        duracion_unidad=UnidadDuracion.DIAS,
        fecha_inicio_plan=date(2025, 1, 6),
    )


def test_cadena_lineal_camino_critico():
    """Tres actividades en serie: A(5d) → B(3d) → C(2d). Todas críticas."""
    a = _crear_actividad("A", 5, "Diseño")
    b = _crear_actividad("B", 3, "Ejecución")
    c = _crear_actividad("C", 2, "Pruebas")

    actividades = [a, b, c]
    precedencias = [
        PrecedenciaActividad("P1", "A", "B", TipoPrelacion.FS, 0, 0, True),
        PrecedenciaActividad("P2", "B", "C", TipoPrelacion.FS, 0, 0, True),
    ]

    resultado = calcular_cpm(actividades, precedencias)

    assert len(resultado.actividades_criticas) == 3
    assert set(resultado.actividades_criticas) == {"A", "B", "C"}

    # A: ES=lunes 6/1, EF=10/1 (5 días)
    ra = next(r for r in resultado.actividades if r.actividad_id == "A")
    assert ra.es_critico
    assert ra.holgura_total_horas == 0
    assert ra.fecha_inicio_temprano == date(2025, 1, 6)
    assert ra.fecha_fin_temprano == date(2025, 1, 10)

    # B: ES=11/1, EF=13/1 (3 días)
    rb = next(r for r in resultado.actividades if r.actividad_id == "B")
    assert rb.es_critico
    assert rb.fecha_inicio_temprano == date(2025, 1, 11)
    assert rb.fecha_fin_temprano == date(2025, 1, 13)

    # C: ES=14/1, EF=15/1 (2 días)
    rc = next(r for r in resultado.actividades if r.actividad_id == "C")
    assert rc.es_critico
    assert rc.fecha_inicio_temprano == date(2025, 1, 14)
    assert rc.fecha_fin_temprano == date(2025, 1, 15)

    assert resultado.duracion_total_proyecto_horas == 10  # 5+3+2 días = 10 días


def test_actividad_no_critica_con_holgura():
    """Actividad con holgura porque tiene un paralelo más largo."""
    a = _crear_actividad("A", 10, "Larga")
    b = _crear_actividad("B", 2, "Corta paralela")
    c = _crear_actividad("C", 1, "Final")

    actividades = [a, b, c]
    precedencias = [
        PrecedenciaActividad("P1", "A", "C", TipoPrelacion.FS, 0, 0, True),
        PrecedenciaActividad("P2", "B", "C", TipoPrelacion.FS, 0, 0, True),
    ]

    resultado = calcular_cpm(actividades, precedencias)

    ra = next(r for r in resultado.actividades if r.actividad_id == "A")
    rb = next(r for r in resultado.actividades if r.actividad_id == "B")
    rc = next(r for r in resultado.actividades if r.actividad_id == "C")

    assert ra.es_critico
    assert not rb.es_critico  # B tiene holgura porque A es más larga
    assert rc.es_critico

    # B: ES=6/1, EF=7/1, pero C empieza el 16/1 (después de A que termina el 15/1 + 1 día FS)
    # Holgura libre de B = 16/1 - 7/1 = 9 días = 72 horas
    assert rb.holgura_total_horas > 0
    assert rb.holgura_libre_horas == 72  # 9 días * 8h


def test_retardo_entre_actividades():
    """Prelación FS con retardo de 2 días."""
    a = _crear_actividad("A", 5, "Secado")
    b = _crear_actividad("B", 3, "Pintura")

    actividades = [a, b]
    precedencias = [
        PrecedenciaActividad("P1", "A", "B", TipoPrelacion.FS, 16, 0, True)  # 16h = 2 días
    ]

    resultado = calcular_cpm(actividades, precedencias)

    ra = next(r for r in resultado.actividades if r.actividad_id == "A")
    rb = next(r for r in resultado.actividades if r.actividad_id == "B")

    # A: ES=6/1, EF=10/1
    assert ra.fecha_fin_temprano == date(2025, 1, 10)
    # B: ES = EF_A + 1 día (FS) + 2 días (retardo) = 13/1, EF = 15/1
    assert rb.fecha_inicio_temprano == date(2025, 1, 13)
    assert rb.fecha_fin_temprano == date(2025, 1, 15)


def test_ciclo_detectado():
    """Una red con ciclo debe lanzar error."""
    a = _crear_actividad("A", 5, "A")
    b = _crear_actividad("B", 3, "B")

    actividades = [a, b]
    precedencias = [
        PrecedenciaActividad("P1", "A", "B", TipoPrelacion.FS, 0, 0, True),
        PrecedenciaActividad("P2", "B", "A", TipoPrelacion.FS, 0, 0, True),  # ciclo
    ]

    with pytest.raises(ErrorProgramacion):
        calcular_cpm(actividades, precedencias)


def test_actividad_sin_predecesores_usa_fecha_proyecto():
    """Actividad sin predecesores usa fecha_inicio_proyecto indicada."""
    a = _crear_actividad("A", 5, "Inicio")

    actividades = [a]
    precedencias = []

    resultado = calcular_cpm(
        actividades, precedencias, fecha_inicio_proyecto=date(2025, 3, 1)
    )

    ra = next(r for r in resultado.actividades if r.actividad_id == "A")
    assert ra.fecha_inicio_temprano == date(2025, 3, 1)
    assert ra.fecha_fin_temprano == date(2025, 3, 5)


def test_lista_vacia():
    """Lista vacía devuelve resultado vacío."""
    resultado = calcular_cpm([], [])
    assert resultado.actividades == []
    assert resultado.actividades_criticas == []
    assert resultado.duracion_total_proyecto_horas == 0


# =============================================================================
# Integración con entidades de dominio existentes
# =============================================================================


def test_actividad_vincula_a_actividad_contable():
    """Una actividad programada puede vincularse a una actividad contable existente."""
    actividad = ActividadProgramada(
        actividad_id="ACT-001",
        nombre="Montaje de estructura",
        tipo_actividad="obra",
        subdominio_iae_codigo="5",
        duracion_horas=40,
        duracion_unidad=UnidadDuracion.HORAS,
        fecha_inicio_plan=date(2025, 2, 3),
    )
    assert actividad.actividad_id == "ACT-001"
    assert actividad.subdominio_iae_codigo == "5"
    assert actividad.duracion_dias == 5  # 40h / 8h = 5 días


def test_hito_creacion():
    """Creación de hito vinculado a actividad."""
    hito = Hito(
        hito_id="H-001",
        nombre="Revisión de planos",
        actividad_id="ACT-001",
        tipo="REVISION",
        fecha_planificada=date(2025, 2, 10),
        critico=True,
    )
    assert hito.hito_id == "H-001"
    assert hito.critico


def test_prelacion_no_permite_misma_actividad():
    """Una actividad no puede depender de sí misma."""
    with pytest.raises(ValueError):
        PrecedenciaActividad("P1", "A", "A", TipoPrelacion.FS, 0, 0, True)


def test_tipo_prelacion_invalido():
    with pytest.raises(ValueError):
        PrecedenciaActividad(
            "P1", "A", "B", "XX", 0, 0, True  # type: ignore[arg-type]
        )
