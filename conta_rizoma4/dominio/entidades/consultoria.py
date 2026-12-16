# -*- coding: utf-8 -*-
"""
Entidades de dominio de Consultoría — servicios empresariales.
==============================================================

Entidades específicas del dominio de consultoría para custodia de operaciones
contables (asesoría, auditoría, asesoría empresarial).
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date
from typing import Optional


@dataclass(frozen=True)
class OperacionConsultoria:
    """Operación de negocio del dominio de consultoría con contabilización."""

    operacion_id: str
    nombre: str
    subdominio_iae_codigo: str = "V"
    tipo_operacion: str = "servicio"  # servicio | venta | gasto | compra | subvencion
    tercero_id: Optional[str] = None
    fecha: Optional[date] = None
    importe_base_centimos: int = 0
    tipo_iva_centimos: int = 2100
    estado: str = "BORRADOR"
    observaciones: Optional[str] = None
    arquetipo_id: Optional[str] = None


@dataclass(frozen=True)
class LineaConsultoria:
    """Línea de concepto de una operación de consultoría."""

    linea_id: str
    operacion_id: str
    concepto: str
    cantidad_centimos: int = 0
    precio_unitario_centimos: int = 0
    tipo_iva_centimos: int = 2100
