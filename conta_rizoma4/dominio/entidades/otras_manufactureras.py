# -*- coding: utf-8 -*-
"""
Entidades de dominio de Otras industrias manufactureras (IAE División 4).
=========================================================================

Entidades específicas del dominio de otras manufactureras para custodia de
operaciones contables.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date
from typing import Optional


@dataclass(frozen=True)
class OperacionOtrasManufactureras:
    """Operación de negocio del dominio de otras manufactureras."""

    operacion_id: str
    nombre: str
    subdominio_iae_codigo: str = "4"
    tipo_operacion: str = "venta"
    tercero_id: Optional[str] = None
    fecha: Optional[date] = None
    importe_base_centimos: int = 0
    tipo_iva_centimos: int = 2100
    estado: str = "BORRADOR"
    observaciones: Optional[str] = None
    arquetipo_id: Optional[str] = None


@dataclass(frozen=True)
class LineaOtrasManufactureras:
    """Línea de concepto de una operación de otras manufactureras."""

    linea_id: str
    operacion_id: str
    concepto: str
    cantidad_centimos: int = 0
    precio_unitario_centimos: int = 0
    tipo_iva_centimos: int = 2100
