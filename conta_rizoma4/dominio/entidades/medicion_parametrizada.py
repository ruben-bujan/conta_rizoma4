# -*- coding: utf-8 -*-
"""
Entidades de medición parametrizada — tipos de medición y fórmulas (SISIC 0404/0405).
===================================================================================

Modela tipos de medición con fórmulas y parámetros múltiples (ConPar1-9),
permitiendo mediciones complejas sobre unidades de obra, no solo cantidad
simple.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date
from decimal import Decimal
from typing import Optional


@dataclass
class TipoMedicion:
    """Tipo de medición con fórmula y parámetros (SISIC 0404)."""

    tipo_medicion_id: str
    descripcion: str
    tipo_medicion_n1: str  # ej. "Tierra", "Hormigón", "Asfalto"
    tipo_medicion_n2: str  # ej. "Excavación", "Vaciado", "Compactación"
    formula: Optional[str] = None  # fórmula de cálculo (ej. "Base*(1+IVA%)")
    parametros: Optional[str] = None  # JSON con parámetros ConPar1-9
    activo: bool = True

    def __post_init__(self) -> None:
        if not self.tipo_medicion_id:
            raise ValueError("tipo_medicion_id es obligatorio")
        if not self.descripcion:
            raise ValueError("descripcion es obligatoria")
        if not self.tipo_medicion_n1:
            raise ValueError("tipo_medicion_n1 es obligatorio")
        if not self.tipo_medicion_n2:
            raise ValueError("tipo_medicion_n2 es obligatorio")


@dataclass
class MedicionParametrizada:
    """
    Medición con valores de parámetros múltiples (SISIC 0405).

    Permite almacenar hasta 9 valores de parámetros por medición,
    además de la cantidad base medida.
    """

    medicion_id: str
    obra_id: str
    partida_id: str
    tipo_medicion_id: str
    fecha_medicion: date
    cantidad_base_centimos: int = 0  # cantidad base en unidades de medida
    valor_parametro_1: Optional[Decimal] = None
    valor_parametro_2: Optional[Decimal] = None
    valor_parametro_3: Optional[Decimal] = None
    valor_parametro_4: Optional[Decimal] = None
    valor_parametro_5: Optional[Decimal] = None
    valor_parametro_6: Optional[Decimal] = None
    valor_parametro_7: Optional[Decimal] = None
    valor_parametro_8: Optional[Decimal] = None
    valor_parametro_9: Optional[Decimal] = None
    estado: str = "BORRADOR"  # BORRADOR | REVISADA | APROBADA | CERTIFICADA | FACTURADA
    observaciones: str = ""

    def __post_init__(self) -> None:
        if not self.medicion_id:
            raise ValueError("medicion_id es obligatorio")
        if not self.obra_id:
            raise ValueError("obra_id es obligatorio")
        if not self.partida_id:
            raise ValueError("partida_id es obligatorio")
        if not self.tipo_medicion_id:
            raise ValueError("tipo_medicion_id es obligatorio")
        if self.cantidad_base_centimos < 0:
            raise ValueError("La cantidad base no puede ser negativa")
