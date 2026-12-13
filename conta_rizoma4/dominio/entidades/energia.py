# -*- coding: utf-8 -*-
"""
Entidades de dominio de Energía y agua (IAE División 1).
=========================================================

Entidades específicas del dominio de energía y agua para custodia de
operaciones contables.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date
from typing import Optional


@dataclass(frozen=True)
class OperacionEnergia:
    """Operación de negocio del dominio de energía y agua."""

    operacion_id: str
    nombre: str
    subdominio_iae_codigo: str = "1"
    tipo_operacion: str = "servicio"
    tercero_id: Optional[str] = None
    fecha: Optional[date] = None
    importe_base_centimos: int = 0
    tipo_iva_centimos: int = 2100
    estado: str = "BORRADOR"
    observaciones: Optional[str] = None
    arquetipo_id: Optional[str] = None


@dataclass(frozen=True)
class LineaEnergia:
    """Línea de concepto de una operación de energía y agua."""

    linea_id: str
    operacion_id: str
    concepto: str
    cantidad_centimos: int = 0
    precio_unitario_centimos: int = 0
    tipo_iva_centimos: int = 2100
