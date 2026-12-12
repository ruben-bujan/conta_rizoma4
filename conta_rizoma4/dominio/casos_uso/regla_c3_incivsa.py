# -*- coding: utf-8 -*-
"""
Regla C3 — INCIVSA: redondeo por fila a céntimos con ROUND_HALF_UP.
=================================================================

Implementa la regla C3 del plan de cierre de brechas: redondeo individual
por fila (línea de asiento) a céntimos enteros, conservando el importe
original y la diferencia de redondeo. Si un grupo no cuadra tras aplicar
la regla, el resultado es NO_DETERMINADO y no se proponen líneas
contables automáticamente.

No contiene catálogo oficial ni elige qué reglas aplicar. Es infraestructura
para que el responsable contable aplique la regla con evidencia documental.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from decimal import Decimal, ROUND_HALF_UP
from typing import Optional


@dataclass(frozen=True)
class LineaRedondeoC3:
    """Una fila de asiento con su importe original y redondeado."""

    fila_id: str
    concepto: str
    importe_original_centimos: int
    importe_redondeado_centimos: int
    diferencia_redondeo_centimos: int
    grupo_id: str


@dataclass(frozen=True)
class ResultadoC3:
    """Resultado de aplicar la regla C3 a un grupo de filas."""

    grupo_id: str
    total_original_centimos: int
    total_redondeado_centimos: int
    diferencia_total_centimos: int
    filas: tuple[LineaRedondeoC3, ...]
    cuadra: bool
    estado: str  # "CUADRA" | "NO_DETERMINADO"
    requiere_evidencia: bool


def _centimos(valor: Decimal | int | float | None) -> int:
    if valor is None:
        return 0
    d = Decimal(str(valor))
    return int(d.quantize(Decimal("1"), rounding=ROUND_HALF_UP))


def aplicar_regla_c3(
    *,
    grupo_id: str,
    filas: list[dict[str, any]],
) -> ResultadoC3:
    """
    Aplica la regla C3 a un grupo de filas de asiento.

    Cada fila es un dict con: fila_id, concepto, importe (puede ser Decimal,
    int o float con más de 2 decimales). Redondea cada fila individualmente
    a céntimos con ROUND_HALF_UP, conserva el original y calcula la
    diferencia. Si la suma de redondeados no coincide con el redondeo del
    total, el grupo no cuadra y requiere evidencia documental.

    Args:
        grupo_id: Identificador del grupo INCIVSA.
        filas: Lista de filas con claves fila_id, concepto, importe.

    Returns:
        ResultadoC3 con el estado y las filas redondeadas.
    """
    lineas_redondeo: list[LineaRedondeoC3] = []
    total_original = 0
    total_redondeado = 0

    for fila in filas:
        fila_id = fila["fila_id"]
        concepto = fila.get("concepto", "")
        importe_raw = fila["importe"]

        importe_original = _centimos(importe_raw)
        importe_redondeado = _centimos(Decimal(str(importe_raw)) / Decimal("100")) * 100
        # Redondeo a céntimos: convertir a euros con 2 decimales y volver a céntimos
        importe_en_euros = Decimal(str(importe_raw)) / Decimal("100")
        importe_redondeado_euros = importe_en_euros.quantize(
            Decimal("0.01"), rounding=ROUND_HALF_UP
        )
        importe_redondeado = int(importe_redondeado_euros * Decimal("100"))
        diferencia = importe_redondeado - importe_original

        lineas_redondeo.append(
            LineaRedondeoC3(
                fila_id=fila_id,
                concepto=concepto,
                importe_original_centimos=importe_original,
                importe_redondeado_centimos=importe_redondeado,
                diferencia_redondeo_centimos=diferencia,
                grupo_id=grupo_id,
            )
        )
        total_original += importe_original
        total_redondeado += importe_redondeado

    diferencia_total = total_redondeado - total_original
    cuadra = diferencia_total == 0

    if cuadra:
        estado = "CUADRA"
        requiere_evidencia = False
    else:
        estado = "NO_DETERMINADO"
        requiere_evidencia = True

    return ResultadoC3(
        grupo_id=grupo_id,
        total_original_centimos=total_original,
        total_redondeado_centimos=total_redondeado,
        diferencia_total_centimos=diferencia_total,
        filas=tuple(lineas_redondeo),
        cuadra=cuadra,
        estado=estado,
        requiere_evidencia=requiere_evidencia,
    )


def generar_lineas_contables_desde_c3(
    resultado: ResultadoC3,
) -> Optional[list[dict[str, any]]]:
    """
    Genera líneas contables propuestas desde un resultado C3 que cuadra.

    Retorna None si el grupo no cuadra (requiere evidencia antes de
    proponer líneas contables).
    """
    if not resultado.cuadra or resultado.requiere_evidencia:
        return None

    lineas: list[dict[str, any]] = []
    for fila in resultado.filas:
        if fila.diferencia_redondeo_centimos != 0:
            lineas.append(
                {
                    "fila_id": fila.fila_id,
                    "concepto": fila.concepto,
                    "importe_original": fila.importe_original_centimos,
                    "importe_redondeado": fila.importe_redondeado_centimos,
                    "diferencia_redondeo": fila.diferencia_redondeo_centimos,
                    "grupo_id": fila.grupo_id,
                    "estado": "REDONDEADO_C3",
                }
            )
        else:
            lineas.append(
                {
                    "fila_id": fila.fila_id,
                    "concepto": fila.concepto,
                    "importe_original": fila.importe_original_centimos,
                    "importe_redondeado": fila.importe_redondeado_centimos,
                    "diferencia_redondeo": 0,
                    "grupo_id": fila.grupo_id,
                    "estado": "SIN_REDONDEO",
                }
            )
    return lineas
