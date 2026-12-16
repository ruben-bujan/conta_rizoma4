# -*- coding: utf-8 -*-
"""
Entidades de dominio de Turismo — agencias y operadores turísticos.
===================================================================

Entidades específicas del dominio de turismo para custodia de operaciones
contables (paquetes turísticos, alojamiento, gastos de agencia).
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date
from typing import Optional


@dataclass(frozen=True)
class OperacionTurismo:
    """Operación de negocio del dominio de turismo con contabilización."""

    operacion_id: str
    nombre: str
    subdominio_iae_codigo: str = "W"
    tipo_operacion: str = "servicio"  # servicio | venta | gasto | compra | subvencion
    tercero_id: Optional[str] = None
    fecha: Optional[date] = None
    importe_base_centimos: int = 0
    tipo_iva_centimos: int = 2100
    estado: str = "BORRADOR"
    observaciones: Optional[str] = None
    arquetipo_id: Optional[str] = None


@dataclass(frozen=True)
class LineaTurismo:
    """Línea de concepto de una operación de turismo."""

    linea_id: str
    operacion_id: str
    concepto: str
    cantidad_centimos: int = 0
    precio_unitario_centimos: int = 0
    tipo_iva_centimos: int = 2100
