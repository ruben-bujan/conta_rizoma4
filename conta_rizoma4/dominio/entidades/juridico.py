# -*- coding: utf-8 -*-
"""
Entidades de dominio de Jurídico — servicios legales y abogacía.
=================================================================

Entidades específicas del dominio jurídico para custodia de operaciones
contables (servicios jurídicos, gastos de procurador/notario).
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date
from typing import Optional


@dataclass(frozen=True)
class OperacionJuridico:
    """Operación de negocio del dominio jurídico con contabilización."""

    operacion_id: str
    nombre: str
    subdominio_iae_codigo: str = "J"
    tipo_operacion: str = "servicio"  # servicio | venta | gasto | compra
    tercero_id: Optional[str] = None
    fecha: Optional[date] = None
    importe_base_centimos: int = 0
    tipo_iva_centimos: int = 2100
    estado: str = "BORRADOR"
    observaciones: Optional[str] = None
    arquetipo_id: Optional[str] = None


@dataclass(frozen=True)
class LineaJuridico:
    """Línea de concepto de una operación jurídica."""

    linea_id: str
    operacion_id: str
    concepto: str
    cantidad_centimos: int = 0
    precio_unitario_centimos: int = 0
    tipo_iva_centimos: int = 2100
