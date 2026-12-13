# -*- coding: utf-8 -*-
"""
Entidades de dominio de Ciencia — investigación / metaciencia.
===============================================================

Entidades específicas del dominio científico para custodia de operaciones
contables (servicios de investigación, gastos de laboratorio, subvenciones).
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date
from typing import Optional


@dataclass(frozen=True)
class OperacionCiencia:
    """Operación de negocio del dominio de ciencia con contabilización."""

    operacion_id: str
    nombre: str
    subdominio_iae_codigo: str = "C"
    tipo_operacion: str = "servicio"  # servicio | venta | gasto | compra | subvencion
    tercero_id: Optional[str] = None
    fecha: Optional[date] = None
    importe_base_centimos: int = 0
    tipo_iva_centimos: int = 2100
    estado: str = "BORRADOR"
    observaciones: Optional[str] = None
    arquetipo_id: Optional[str] = None


@dataclass(frozen=True)
class LineaCiencia:
    """Línea de concepto de una operación de ciencia."""

    linea_id: str
    operacion_id: str
    concepto: str
    cantidad_centimos: int = 0
    precio_unitario_centimos: int = 0
    tipo_iva_centimos: int = 2100
