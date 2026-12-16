# -*- coding: utf-8 -*-
"""
Entidades de dominio de Sanidad Privada — servicios sanitarios.
===============================================================

Entidades específicas del dominio de sanidad privada para custodia de operaciones
contables (hospitalización, consultas, material sanitario, subvenciones).
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date
from typing import Optional


@dataclass(frozen=True)
class OperacionSanidadPrivada:
    """Operación de negocio del dominio de sanidad privada con contabilización."""

    operacion_id: str
    nombre: str
    subdominio_iae_codigo: str = "S"
    tipo_operacion: str = "servicio"  # servicio | venta | gasto | compra | subvencion
    tercero_id: Optional[str] = None
    fecha: Optional[date] = None
    importe_base_centimos: int = 0
    tipo_iva_centimos: int = 2100
    estado: str = "BORRADOR"
    observaciones: Optional[str] = None
    arquetipo_id: Optional[str] = None


@dataclass(frozen=True)
class LineaSanidadPrivada:
    """Línea de concepto de una operación de sanidad privada."""

    linea_id: str
    operacion_id: str
    concepto: str
    cantidad_centimos: int = 0
    precio_unitario_centimos: int = 0
    tipo_iva_centimos: int = 2100
