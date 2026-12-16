# -*- coding: utf-8 -*-
"""
Entidades de informe comparativo — desviaciones, precisión, confianza (SISIC).
===============================================================================

Modela la comparación entre presupuesto, ejecutado, certificado y
contabilizado por partida y obra, calculando desviaciones absolutas y
relativas, índice de confianza y precisión.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date
from decimal import Decimal
from typing import Optional


@dataclass
class DesviacionPartida:
    """Desviación de una partida de presupuesto vs ejecutado/certificado."""

    partida_id: str
    actividad_id: str
    proyecto_id: Optional[str] = None
    codigo_capitulo: str = ""
    descripcion: str = ""
    unidad_medida: str = ""

    # Presupuesto
    cantidad_presupuestada: Decimal = Decimal("0")
    precio_unitario_presupuesto: Decimal = Decimal("0")
    importe_presupuestado: Decimal = Decimal("0")

    # Ejecutado (medido + certificado)
    cantidad_ejecutada: Decimal = Decimal("0")
    importe_ejecutado: Decimal = Decimal("0")

    # Certificado (facturado/cobrado)
    cantidad_certificada: Decimal = Decimal("0")
    importe_certificado: Decimal = Decimal("0")

    # Contabilizado (asiento contable)
    importe_contabilizado: Decimal = Decimal("0")

    # Desviaciones
    desviacion_cantidad: Decimal = Decimal("0")
    desviacion_importe_presupuesto_vs_ejecutado: Decimal = Decimal("0")
    desviacion_importe_presupuesto_vs_certificado: Decimal = Decimal("0")
    desviacion_importe_ejecutado_vs_certificado: Decimal = Decimal("0")

    # Porcentajes
    porcentaje_avance_cantidad: Decimal = Decimal("0")  # ejecutado / presupuestado
    porcentaje_avance_importe: Decimal = Decimal("0")   # ejecutado / presupuestado
    porcentaje_certificacion: Decimal = Decimal("0")    # certificado / ejecutado

    # Índices de calidad
    indice_confianza: Decimal = Decimal("0")   # 0-1, cuán confiable es la medición
    indice_precision: Decimal = Decimal("0")   # 0-1, cuán preciso es el certificado vs contable
    estado: str = "ACTIVO"

    def __post_init__(self) -> None:
        if not self.partida_id:
            raise ValueError("partida_id es obligatorio")
        if not self.actividad_id:
            raise ValueError("actividad_id es obligatorio")


@dataclass
class ResumenActividad:
    """Resumen comparativo de una actividad completa."""

    actividad_id: str
    nombre_actividad: str
    proyecto_id: Optional[str] = None

    importe_presupuestado_total: Decimal = Decimal("0")
    importe_ejecutado_total: Decimal = Decimal("0")
    importe_certificado_total: Decimal = Decimal("0")
    importe_contabilizado_total: Decimal = Decimal("0")

    desviacion_total_presupuesto_vs_ejecutado: Decimal = Decimal("0")
    desviacion_total_presupuesto_vs_certificado: Decimal = Decimal("0")

    porcentaje_avance_global: Decimal = Decimal("0")
    indice_confianza_global: Decimal = Decimal("0")
    indice_precision_global: Decimal = Decimal("0")

    numero_partidas: int = 0
    partidas_con_desviacion: int = 0

    fecha_calculo: Optional[date] = None

    def __post_init__(self) -> None:
        if not self.actividad_id:
            raise ValueError("actividad_id es obligatorio")
        if not self.nombre_actividad:
            raise ValueError("nombre_actividad es obligatorio")


@dataclass
class ResumenProyecto:
    """Resumen comparativo de un proyecto (agrupa múltiples obras)."""

    proyecto_id: str
    nombre_proyecto: str

    importe_presupuestado_total: Decimal = Decimal("0")
    importe_ejecutado_total: Decimal = Decimal("0")
    importe_certificado_total: Decimal = Decimal("0")
    importe_contabilizado_total: Decimal = Decimal("0")

    desviacion_total_presupuesto_vs_ejecutado: Decimal = Decimal("0")
    desviacion_total_presupuesto_vs_certificado: Decimal = Decimal("0")

    porcentaje_avance_global: Decimal = Decimal("0")
    indice_confianza_global: Decimal = Decimal("0")
    indice_precision_global: Decimal = Decimal("0")

    numero_obras: int = 0
    numero_partidas: int = 0

    fecha_calculo: Optional[date] = None

    def __post_init__(self) -> None:
        if not self.proyecto_id:
            raise ValueError("proyecto_id es obligatorio")
        if not self.nombre_proyecto:
            raise ValueError("nombre_proyecto es obligatorio")
