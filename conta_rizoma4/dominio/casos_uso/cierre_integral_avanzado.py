# -*- coding: utf-8 -*-
"""
Periodificaciones, amortizaciones y deterioros — Tramo 4 del PLAN_CIERRE_BRECHAS.md.
=================================================================================

Propiedades de cierre derivadas (no ejecutadas automáticamente sobre el mayor).
Cada función devuelve una propuesta de asiento que requiere validación humana
antes de registrarse como representación contable.

Ningún cambio altera asientos existentes ni el mayor. Todo es una hoja de
trabajo para el cierre del ejercicio.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date, datetime
from typing import Optional

from ..entidades.contables import Linea


@dataclass(frozen=True)
class PropuestaPeriodificacion:
    """Propuesta de periodoferencia de ingreso o gasto entre ejercicios."""

    cuenta_origen: str  # 480 (activo) o 485 (pasivo)
    cuenta_destino: str  # cuenta de PyG (6xx o 7xx)
    importe_total_centimos: int
    importe_devengado_centimos: int
    importe_pendiente_centimos: int
    fecha_inicio: date
    fecha_fin: date
    fecha_cierre_ejercicio: date
    motivo: str


@dataclass(frozen=True)
class PropuestaAmortizacion:
    """Propuesta de dotación a amortización del inmovilizado."""

    cuenta_inmovilizado: str  # 21x, 22x, etc.
    cuenta_amortizacion_acumulada: str  # 28x
    cuenta_gasto_amortizacion: str  # 681, 682
    importe_anual_centimos: int
    ejercicio: int
    motivo: str


@dataclass(frozen=True)
class PropuestaDeterioro:
    """Propuesta de deterioro de valor de activo."""

    cuenta_activo: str  # 21x, 22x, 3x, etc.
    cuenta_deterioro: str  # 29x, 39x, etc.
    cuenta_gasto_deterioro: str  # 691, 692
    importe_libros_centimos: int
    importe_recuperable_centimos: int
    importe_deterioro_centimos: int
    ejercicio: int
    motivo: str


@dataclass(frozen=True)
class PropuestaCierreIntegral:
    """Conjunto de propuestas de cierre para un ejercicio."""

    ejercicio: int
    periodificaciones: tuple[PropuestaPeriodificacion, ...] = ()
    amortizaciones: tuple[PropuestaAmortizacion, ...] = ()
    deterioros: tuple[PropuestaDeterioro, ...] = ()
    requiere_revision_humana: bool = True


def calcular_periodificacion(
    *,
    cuenta_origen: str,
    cuenta_destino: str,
    importe_total_centimos: int,
    fecha_inicio: date,
    fecha_fin: date,
    fecha_cierre_ejercicio: date,
    motivo: str,
) -> PropuestaPeriodificacion:
    """
    Calcula el importe a devengar entre ejercicios para una periodificación.

    Si la fecha de cierre del ejercicio cae dentro del periodo de
    devengo, solo la parte correspondiente al ejercicio actual se
    devenga; el resto queda pendiente para el siguiente ejercicio.

    Retorna una propuesta; no modifica ningún asiento.
    """
    if fecha_fin <= fecha_inicio:
        raise ValueError("La fecha fin debe ser posterior a la fecha inicio")
    if importe_total_centimos < 0:
        raise ValueError("El importe total no puede ser negativo")
    if cuenta_origen not in ("480", "485"):
        raise ValueError("La cuenta origen de periodificación debe ser 480 o 485")

    dias_total = (fecha_fin - fecha_inicio).days
    if dias_total == 0:
        raise ValueError("El periodo de devengo debe tener al menos un día")

    dias_devengados = (fecha_cierre_ejercicio - fecha_inicio).days
    if dias_devengados < 0:
        dias_devengados = 0
    elif dias_devengados > dias_total:
        dias_devengados = dias_total

    importe_devengado = int(
        (importe_total_centimos * dias_devengados) / dias_total
    )
    importe_pendiente = importe_total_centimos - importe_devengado

    return PropuestaPeriodificacion(
        cuenta_origen=cuenta_origen,
        cuenta_destino=cuenta_destino,
        importe_total_centimos=importe_total_centimos,
        importe_devengado_centimos=importe_devengado,
        importe_pendiente_centimos=importe_pendiente,
        fecha_inicio=fecha_inicio,
        fecha_fin=fecha_fin,
        fecha_cierre_ejercicio=fecha_cierre_ejercicio,
        motivo=motivo,
    )


def lineas_periodificacion_devengo(
    propuesta: PropuestaPeriodificacion,
) -> tuple[Linea, ...]:
    """
    Genera las líneas de asiento propuestas para devengar la parte
    correspondiente al ejercicio actual.

    Si la cuenta_origen es 480 (activo, periodoferencia de gasto):
      DEBE cuenta_destino (gasto) / HABER 480
    Si la cuenta_origen es 485 (pasivo, periodoferencia de ingreso):
      DEBE 485 / HABER cuenta_destino (ingreso)
    """
    if propuesta.importe_devengado_centimos == 0:
        return ()

    if propuesta.cuenta_origen == "480":
        return (
            Linea(propuesta.cuenta_destino, debe=propuesta.importe_devengado_centimos),
            Linea("480", haber=propuesta.importe_devengado_centimos),
        )
    else:  # 485
        return (
            Linea("485", debe=propuesta.importe_devengado_centimos),
            Linea(propuesta.cuenta_destino, haber=propuesta.importe_devengado_centimos),
        )


def calcular_amortizacion(
    *,
    cuenta_inmovilizado: str,
    cuenta_amortizacion_acumulada: str,
    cuenta_gasto_amortizacion: str,
    importe_anual_centimos: int,
    ejercicio: int,
    motivo: str,
) -> PropuestaAmortizacion:
    """
    Genera una propuesta de dotación a amortización para un ejercicio.

    No verifica vida útil ni coeficiente de amortización; esos parámetros
    deben venir del responsable contable.
    """
    if importe_anual_centimos < 0:
        raise ValueError("El importe anual de amortización no puede ser negativo")
    return PropuestaAmortizacion(
        cuenta_inmovilizado=cuenta_inmovilizado,
        cuenta_amortizacion_acumulada=cuenta_amortizacion_acumulada,
        cuenta_gasto_amortizacion=cuenta_gasto_amortizacion,
        importe_anual_centimos=importe_anual_centimos,
        ejercicio=ejercicio,
        motivo=motivo,
    )


def lineas_amortizacion(
    propuesta: PropuestaAmortizacion,
) -> tuple[Linea, ...]:
    """
    Genera las líneas de asiento propuestas para la amortización.

    DEBE gasto de amortización / HABER amortización acumulada.
    """
    if propuesta.importe_anual_centimos == 0:
        return ()
    return (
        Linea(propuesta.cuenta_gasto_amortizacion, debe=propuesta.importe_anual_centimos),
        Linea(
            propuesta.cuenta_amortizacion_acumulada,
            haber=propuesta.importe_anual_centimos,
        ),
    )


def calcular_deterioro(
    *,
    cuenta_activo: str,
    cuenta_deterioro: str,
    cuenta_gasto_deterioro: str,
    importe_libros_centimos: int,
    importe_recuperable_centimos: int,
    ejercicio: int,
    motivo: str,
) -> PropuestaDeterioro:
    """
    Genera una propuesta de deterioro de valor de activo.

    El importe de deterioro es la diferencia entre valor en libros y
    valor recuperable, solo si el primero es mayor.
    """
    if importe_libros_centimos < 0 or importe_recuperable_centimos < 0:
        raise ValueError("Los importes no pueden ser negativos")
    importe_deterioro = max(0, importe_libros_centimos - importe_recuperable_centimos)
    return PropuestaDeterioro(
        cuenta_activo=cuenta_activo,
        cuenta_deterioro=cuenta_deterioro,
        cuenta_gasto_deterioro=cuenta_gasto_deterioro,
        importe_libros_centimos=importe_libros_centimos,
        importe_recuperable_centimos=importe_recuperable_centimos,
        importe_deterioro_centimos=importe_deterioro,
        ejercicio=ejercicio,
        motivo=motivo,
    )


def lineas_deterioro(
    propuesta: PropuestaDeterioro,
) -> tuple[Linea, ...]:
    """
    Genera las líneas de asiento propuestas para el deterioro.

    DEBE gasto por deterioro / HABER deterioro de valor acumulado.
    """
    if propuesta.importe_deterioro_centimos == 0:
        return ()
    return (
        Linea(propuesta.cuenta_gasto_deterioro, debe=propuesta.importe_deterioro_centimos),
        Linea(propuesta.cuenta_deterioro, haber=propuesta.importe_deterioro_centimos),
    )


def generar_propuestas_cierre_integral(
    ejercicio: int,
    periodificaciones: tuple[PropuestaPeriodificacion, ...] = (),
    amortizaciones: tuple[PropuestaAmortizacion, ...] = (),
    deterioros: tuple[PropuestaDeterioro, ...] = (),
) -> PropuestaCierreIntegral:
    """
    Agrupa todas las propuestas de cierre integral para un ejercicio.

    Siempre requiere revisión humana antes de contabilizar.
    """
    return PropuestaCierreIntegral(
        ejercicio=ejercicio,
        periodificaciones=periodificaciones,
        amortizaciones=amortizaciones,
        deterioros=deterioros,
        requiere_revision_humana=True,
    )


def asiento_propuesto_desde_periodificaciones(
    propuestas: tuple[PropuestaPeriodificacion, ...],
) -> tuple[Linea, ...]:
    """
    Genera todas las líneas de asiento propuestas de periodificación.

    No cuadra necesariamente por sí solo; se combina con las demás
    propuestas antes de validar el asiento completo.
    """
    lineas: list[Linea] = []
    for p in propuestas:
        lineas.extend(lineas_periodificacion_devengo(p))
    return tuple(lineas)


def asiento_propuesto_desde_amortizaciones(
    propuestas: tuple[PropuestaAmortizacion, ...],
) -> tuple[Linea, ...]:
    """Genera todas las líneas de asiento propuestas de amortización."""
    lineas: list[Linea] = []
    for p in propuestas:
        lineas.extend(lineas_amortizacion(p))
    return tuple(lineas)


def asiento_propuesto_desde_deterioros(
    propuestas: tuple[PropuestaDeterioro, ...],
) -> tuple[Linea, ...]:
    """Genera todas las líneas de asiento propuestas de deterioro."""
    lineas: list[Linea] = []
    for p in propuestas:
        lineas.extend(lineas_deterioro(p))
    return tuple(lineas)
