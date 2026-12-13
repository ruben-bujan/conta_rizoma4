# -*- coding: utf-8 -*-
"""
Entidades de dominio de Otros servicios (IAE División 9).
=========================================================

Entidades específicas del dominio de otros servicios para custodia de
operaciones contables.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date
from typing import Optional


@dataclass(frozen=True)
class OperacionOtrosServicios:
    """Operación de negocio del dominio de otros servicios."""

    operacion_id: str
    nombre: str
    subdominio_iae_codigo: str = "9"
    tipo_operacion: str = "servicio"
    tercero_id: Optional[str] = None
    fecha: Optional[date] = None
    importe_base_centimos: int = 0
    tipo_iva_centimos: int = 2100
    estado: str = "BORRADOR"
    observaciones: Optional[str] = None
    arquetipo_id: Optional[str] = None


@dataclass(frozen=True)
class LineaOtrosServicios:
    """Línea de concepto de una operación de otros servicios."""

    linea_id: str
    operacion_id: str
    concepto: str
    cantidad_centimos: int = 0
    precio_unitario_centimos: int = 0
    tipo_iva_centimos: int = 2100
