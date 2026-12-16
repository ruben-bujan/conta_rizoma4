# -*- coding: utf-8 -*-
"""
Tests de PERT (Program Evaluation and Review Technique) con datos sintéticos.
=============================================================================

Valida:
  1. Cálculo del tiempo esperado PERT: (optimista + 4*más_probable + pesimista) / 6
  2. Cálculo de la varianza PERT: ((pesimista - optimista) / 6)^2
  3. Carga de datos sintéticos desde archivo JSON
  4. Cálculo de CPM con las duraciones PERT esperadas
  5. Identificación del camino crítico y holguras
"""
from __future__ import annotations

from datetime import date
from decimal import Decimal, ROUND_HALF_UP

import pytest

from conta_rizoma4.dominio.entidades.programacion import (
    ActividadProgramada,
    PrecedenciaActividad,
    Hito,
    UnidadDuracion,
    TipoPrelacion,
)
from conta_rizoma4.dominio.servicios.programacion import (
    calcular_cpm,
    ErrorProgramacion,
)


# =============================================================================
# Utilidades PERT
# =============================================================================

def tiempo_esperado_pert(optimista: Decimal, mas_probable: Decimal, pesimista: Decimal) -> Decimal:
    """Tiempo esperado PERT: (O + 4M + P) / 6"""
    return ((optimista + Decimal("4") * mas_probable + pesimista) / Decimal("6")).quantize(
        Decimal("0.01"), rounding=ROUND_HALF_UP
    )


def varianza_pert(optimista: Decimal, pesimista: Decimal) -> Decimal:
    """Varianza PERT: ((P - O) / 6)^2"""
    return (((pesimista - optimista) / Decimal("6")) ** 2).quantize(
        Decimal("0.01"), rounding=ROUND_HALF_UP
    )


def desviacion_estandar_pert(optimista: Decimal, pesimista: Decimal) -> Decimal:
    """Desviación estándar PERT: (P - O) / 6"""
    return ((pesimista - optimista) / Decimal("6")).quantize(
        Decimal("0.01"), rounding=ROUND_HALF_UP
    )


# =============================================================================
# Tests de fórmulas PERT
# =============================================================================


def test_tiempo_esperado_pert_formula():
    """Verifica la fórmula del tiempo esperado PERT."""
    # Ejemplo clásico: O=4, M=6, P=8 → TE = (4 + 24 + 8)/6 = 6
    te = tiempo_esperado_pert(Decimal("4"), Decimal("6"), Decimal("8"))
    assert te == Decimal("6.00")

    # Ejemplo asimétrico: O=2, M=5, P=14 → TE = (2 + 20 + 14)/6 = 6
    te = tiempo_esperado_pert(Decimal("2"), Decimal("5"), Decimal("14"))
    assert te == Decimal("6.00")

    # Ejemplo con decimales: O=3.5, M=5.5, P=8.5 → TE = (3.5 + 22 + 8.5)/6 = 5.67
    te = tiempo_esperado_pert(Decimal("3.5"), Decimal("5.5"), Decimal("8.5"))
    assert te == Decimal("5.67")


def test_varianza_pert_formula():
    """Verifica la fórmula de varianza PERT."""
    # O=4, P=8 → V = ((8-4)/6)^2 = (4/6)^2 = 0.444...
    v = varianza_pert(Decimal("4"), Decimal("8"))
    assert v == Decimal("0.44")  # 0.4444... redondeado a 2 decimales

    # O=2, P=14 → V = ((14-2)/6)^2 = (12/6)^2 = 4
    v = varianza_pert(Decimal("2"), Decimal("14"))
    assert v == Decimal("4.00")


def test_desviacion_estandar_pert_formula():
    """Verifica la desviación estándar PERT."""
    # O=4, P=8 → σ = (8-4)/6 = 0.666...
    s = desviacion_estandar_pert(Decimal("4"), Decimal("8"))
    assert s == Decimal("0.67")  # 0.6666... redondeado


# =============================================================================
# Tests de CPM con datos sintéticos PERT
# =============================================================================


def _crear_actividad_pert(
    actividad_id: str,
    nombre: str,
    optimista_horas: Decimal,
    mas_probable_horas: Decimal,
    pesimista_horas: Decimal,
    subdominio_iae: str = "5",
) -> ActividadProgramada:
    """Crea una actividad con duraciones PERT. La duración usada en CPM es el tiempo esperado."""
    te = tiempo_esperado_pert(optimista_horas, mas_probable_horas, pesimista_horas)
    # El tiempo esperado PERT está en unidades de trabajo (días), usarlo directamente
    duracion_dias = int(te)
    return ActividadProgramada(
        actividad_id=actividad_id,
        nombre=nombre,
        tipo_actividad="obra",
        subdominio_iae_codigo=subdominio_iae,
        duracion_horas=duracion_dias,
        duracion_unidad=UnidadDuracion.DIAS,
        fecha_inicio_plan=date(2025, 1, 6),
    )


def test_pert_duraciones_diferentes_generan_camino_critico_distinto():
    """Dos redes con mismas actividades pero diferentes duraciones PERT dan caminos críticos distintos."""
    # Red A: A(5d) → B(10d) → C(5d) → camino crítico por B
    a1 = _crear_actividad_pert("A", "A", Decimal("4"), Decimal("5"), Decimal("6"))  # TE=5
    b1 = _crear_actividad_pert("B", "B", Decimal("8"), Decimal("10"), Decimal("12"))  # TE=10
    c1 = _crear_actividad_pert("C", "C", Decimal("4",), Decimal("5"), Decimal("6"))  # TE=5

    actividades_a = [a1, b1, c1]
    precedencias_a = [
        PrecedenciaActividad("P1", "A", "B", TipoPrelacion.FS, 0, 0, True),
        PrecedenciaActividad("P2", "B", "C", TipoPrelacion.FS, 0, 0, True),
    ]

    # Red B: A(10d) → B(5d) → C(10d) → camino crítico por A y C
    a2 = _crear_actividad_pert("A", "A", Decimal("8"), Decimal("10"), Decimal("12"))  # TE=10
    b2 = _crear_actividad_pert("B", "B", Decimal("4"), Decimal("5"), Decimal("6"))  # TE=5
    c2 = _crear_actividad_pert("C", "C", Decimal("8"), Decimal("10"), Decimal("12"))  # TE=10

    actividades_b = [a2, b2, c2]
    precedencias_b = [
        PrecedenciaActividad("P1", "A", "B", TipoPrelacion.FS, 0, 0, True),
        PrecedenciaActividad("P2", "B", "C", TipoPrelacion.FS, 0, 0, True),
    ]

    resultado_a = calcular_cpm(actividades_a, precedencias_a)
    resultado_b = calcular_cpm(actividades_b, precedencias_b)

    # En red A, B es crítica (duración 10)
    ra = next(r for r in resultado_a.actividades if r.actividad_id == "B")
    assert ra.es_critico

    # En red B, A y C son críticas (duración 10 cada una)
    ra2 = next(r for r in resultado_b.actividades if r.actividad_id == "A")
    rc2 = next(r for r in resultado_b.actividades if r.actividad_id == "C")
    assert ra2.es_critico
    assert rc2.es_critico

    # La duración total del proyecto debe ser mayor en la red B
    assert resultado_b.duracion_total_proyecto_horas > resultado_a.duracion_total_proyecto_horas


def test_pert_con_holgura_y_camino_critico():
    """Red con actividad paralela corta (holgura) y actividad larga (crítica)."""
    # A(10d) → C(5d)
    # B(2d)  → C(5d)  (B es paralela y corta, tiene holgura)
    a = _crear_actividad_pert("A", "Larga", Decimal("8"), Decimal("10"), Decimal("12"))  # TE=10
    b = _crear_actividad_pert("B", "Corta", Decimal("2"), Decimal("2"), Decimal("2"))  # TE=2
    c = _crear_actividad_pert("C", "Final", Decimal("4"), Decimal("5"), Decimal("6"))  # TE=5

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
    assert rc.es_critico
    assert not rb.es_critico  # B tiene holgura porque es más corta que A
    assert rb.holgura_total_horas > 0

    # C empieza después de A (la más larga), no después de B
    # Con prelación FS, C empieza el día siguiente al fin de A
    assert rc.fecha_inicio_temprano == date(2025, 1, 16)  # día después de EF_A=15/1


def test_pert_retardo_entre_actividades():
    """Prelación FS con retardo entre actividades PERT."""
    a = _crear_actividad_pert("A", "Secado", Decimal("8"), Decimal("10"), Decimal("12"))  # TE=10d
    b = _crear_actividad_pert("B", "Pintura", Decimal("4"), Decimal("5"), Decimal("6"))  # TE=5d

    actividades = [a, b]
    precedencias = [
        PrecedenciaActividad("P1", "A", "B", TipoPrelacion.FS, 16, 0, True)  # 2 días de retardo
    ]

    resultado = calcular_cpm(actividades, precedencias)

    ra = next(r for r in resultado.actividades if r.actividad_id == "A")
    rb = next(r for r in resultado.actividades if r.actividad_id == "B")

    # A: EF = 10 días desde inicio (día 6 al 15)
    assert ra.fecha_fin_temprano == date(2025, 1, 15)
    # B: ES = EF_A + 1 día (FS) + 2 días (retardo) = día 18, EF = día 22
    assert rb.fecha_inicio_temprano == date(2025, 1, 18)
    assert rb.fecha_fin_temprano == date(2025, 1, 22)


def test_pert_ciclo_detectado():
    """Una red con ciclo entre actividades PERT debe lanzar error."""
    a = _crear_actividad_pert("A", "A", Decimal("4"), Decimal("5"), Decimal("6"))
    b = _crear_actividad_pert("B", "B", Decimal("4"), Decimal("5"), Decimal("6"))

    actividades = [a, b]
    precedencias = [
        PrecedenciaActividad("P1", "A", "B", TipoPrelacion.FS, 0, 0, True),
        PrecedenciaActividad("P2", "B", "A", TipoPrelacion.FS, 0, 0, True),  # ciclo
    ]

    with pytest.raises(ErrorProgramacion):
        calcular_cpm(actividades, precedencias)


def test_pert_actividad_sin_predecesores_usa_fecha_proyecto():
    """Actividad sin predecesores usa fecha_inicio_proyecto indicada."""
    a = _crear_actividad_pert("A", "Inicio", Decimal("8"), Decimal("10"), Decimal("12"))

    actividades = [a]
    precedencias = []

    resultado = calcular_cpm(
        actividades, precedencias, fecha_inicio_proyecto=date(2025, 3, 1)
    )

    ra = next(r for r in resultado.actividades if r.actividad_id == "A")
    assert ra.fecha_inicio_temprano == date(2025, 3, 1)
    assert ra.fecha_fin_temprano == date(2025, 3, 10)  # 10 días


def test_pert_tres_estimaciones_coherentes():
    """Verifica que optimista <= más_probable <= pesimista produce TE coherente."""
    optimista = Decimal("4")
    mas_probable = Decimal("6")
    pesimista = Decimal("8")

    te = tiempo_esperado_pert(optimista, mas_probable, pesimista)
    # El tiempo esperado debe estar entre optimista y pesimista
    assert optimista <= te <= pesimista
    # Y debe estar cerca del más probable (ponderado)
    assert abs(te - mas_probable) <= Decimal("1.00")


def test_pert_hitos_criticos():
    """Los hitos críticos deben marcarse como tales."""
    a = _crear_actividad_pert("ACT-001", "Cimentación", Decimal("8"), Decimal("10"), Decimal("12"))
    b = _crear_actividad_pert("ACT-002", "Estructura", Decimal("8"), Decimal("10"), Decimal("12"))

    actividades = [a, b]
    precedencias = [
        PrecedenciaActividad("P1", "ACT-001", "ACT-002", TipoPrelacion.FS, 0, 0, True),
    ]

    resultado = calcular_cpm(actividades, precedencias)

    # Ambas actividades están en cadena, ambas críticas
    for r in resultado.actividades:
        assert r.es_critico
        assert r.holgura_total_horas == 0

    # Crear hito crítico vinculado a la última actividad
    hito = Hito(
        hito_id="HIT-001",
        nombre="Estructura terminada",
        actividad_id="ACT-002",
        tipo="ENTREGA",
        fecha_planificada=date(2025, 1, 20),
        critico=True,
    )
    assert hito.critico
    assert hito.actividad_id == "ACT-002"


# =============================================================================
# Test de carga de datos sintéticos (integración con archivo JSON)
# =============================================================================


def test_carga_datos_sinteticos_pert():
    """Verifica que el archivo JSON de datos sintéticos se puede cargar y calcular."""
    import json
    from pathlib import Path

    ruta = Path(
        "/home/ruben/MyProyecto/conta-rizoma4/tests/testdata/datos_sinteticos_pert_edificio.json"
    )
    assert ruta.exists(), f"No se encontró el archivo: {ruta}"

    with open(ruta, "r", encoding="utf-8") as f:
        datos = json.load(f)

    # Verificar estructura
    assert "proyecto" in datos
    assert "actividades" in datos
    assert "prelaciones" in datos
    assert "hitos" in datos

    actividades = datos["actividades"]
    assert len(actividades) == 10

    # Verificar que cada actividad tiene las tres estimaciones PERT
    for a in actividades:
        assert "tiempo_optimista_horas" in a
        assert "tiempo_mas_probable_horas" in a
        assert "tiempo_pesimista_horas" in a
        assert a["tiempo_optimista_horas"] <= a["tiempo_mas_probable_horas"] <= a["tiempo_pesimista_horas"]

    # Verificar prelaciones
    prelaciones = datos["prelaciones"]
    assert len(prelaciones) == 13

    actividades_ids = {a["actividad_id"] for a in actividades}
    for p in prelaciones:
        assert p["actividad_origen_id"] in actividades_ids
        assert p["actividad_destino_id"] in actividades_ids
        assert p["actividad_origen_id"] != p["actividad_destino_id"]

    # Verificar hitos
    hitos = datos["hitos"]
    assert len(hitos) == 4
    for h in hitos:
        assert h["hito_id"]
        assert h["nombre"]
        assert h["tipo"] in ("INICIO", "REVISION", "ENTREGA", "APROBACION", "CIERRE")

    # Calcular CPM con los datos del archivo
    actividades_dominio = []
    for a in actividades:
        te = tiempo_esperado_pert(
            Decimal(str(a["tiempo_optimista_horas"])),
            Decimal(str(a["tiempo_mas_probable_horas"])),
            Decimal(str(a["tiempo_pesimista_horas"])),
        )
        duracion_dias = int((te / Decimal("8")).quantize(Decimal("1"), rounding=ROUND_HALF_UP))
        actividades_dominio.append(
            ActividadProgramada(
                actividad_id=a["actividad_id"],
                nombre=a["nombre"],
                tipo_actividad=a.get("tipo_actividad", "servicio"),
                subdominio_iae_codigo=a.get("subdominio_iae_codigo", "5"),
                duracion_horas=duracion_dias,
                duracion_unidad=UnidadDuracion.DIAS,
                fecha_inicio_plan=date.fromisoformat(a["fecha_inicio_plan"]) if a.get("fecha_inicio_plan") else None,
            )
        )

    prelaciones_dominio = []
    for p in prelaciones:
        prelaciones_dominio.append(
            PrecedenciaActividad(
                prelacion_id=p["prelacion_id"],
                actividad_origen_id=p["actividad_origen_id"],
                actividad_destino_id=p["actividad_destino_id"],
                tipo_prelacion=p["tipo_prelacion"],
                retardo_horas=p["retardo_horas"],
                porcentaje_superposicion=p["porcentaje_superposicion"],
                obligatoria=p["obligatoria"],
            )
        )

    fecha_inicio = date.fromisoformat(datos["proyecto"]["fecha_inicio"])
    resultado = calcular_cpm(actividades_dominio, prelaciones_dominio, fecha_inicio)

    assert len(resultado.actividades_criticas) > 0
    assert resultado.duracion_total_proyecto_horas > 0
    assert resultado.fecha_fin_proyecto_temprano is not None
    assert resultado.ciclos_detectados == []

    # Imprimir resumen para revisión manual
    print("\n=== RESUMEN PERT EDIFICIO ===")
    print(f"Proyecto: {datos['proyecto']['nombre']}")
    print(f"Fecha inicio: {datos['proyecto']['fecha_inicio']}")
    print(f"Fecha fin temprano: {resultado.fecha_fin_proyecto_temprano}")
    print(f"Duración total: {resultado.duracion_total_proyecto_horas} horas")
    print(f"Actividades críticas: {resultado.actividades_criticas}")
    for r in resultado.actividades:
        print(f"  {r.actividad_id}: ES={r.fecha_inicio_temprano}, EF={r.fecha_fin_temprano}, "
              f"LS={r.fecha_inicio_tardio}, LF={r.fecha_fin_tardia}, "
              f"HT={r.holgura_total_horas}h, crítico={r.es_critico}")
