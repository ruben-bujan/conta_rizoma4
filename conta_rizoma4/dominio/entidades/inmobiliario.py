# -*- coding: utf-8 -*-
"""
Entidades de dominio de Inmobiliario — compraventa y alquiler de inmuebles.
==========================================================================

Entidades específicas del dominio inmobiliario para custodia de operaciones
contables (alquiler, gastos de gestión, compraventa).
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date
from typing import Optional


@dataclass(frozen=True)
class OperacionInmobiliario:
    """Operación de negocio del dominio inmobiliario con contabilización."""

    operacion_id: str
    nombre: str
    subdominio_iae_codigo: str = "M"
    tipo_operacion: str = "servicio"  # servicio | venta | gasto | compra | subvencion
    tercero_id: Optional[str] = None
    fecha: Optional[date] = None
    importe_base_centimos: int = 0
    tipo_iva_centimos: int = 2100
    estado: str = "BORRADOR"
    observaciones: Optional[str] = None
    arquetipo_id: Optional[str] = None


@dataclass(frozen=True)
class LineaInmobiliario:
    """Línea de concepto de una operación inmobiliaria."""

    linea_id: str
    operacion_id: str
    concepto: str
    cantidad_centimos: int = 0
    precio_unitario_centimos: int = 0
    tipo_iva_centimos: int = 2100
