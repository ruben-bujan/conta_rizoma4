# -*- coding: utf-8 -*-
"""
Entidades operativas sectoriales genéricas (cualquier subdominio IAE).
=====================================================================

Marco parametrizado por `subdominio_iae_codigo` que da servicio a todos los
sectores económicos de la suite sin tablas ni lógica duplicada por división:
  0 Ganadería independiente, 1 Energía y agua, 2 Industria química/minerales,
  3 Industria metales/mecánica, 4 Otras manufactureras, 5 Construcción,
  6 Comercio, 7 Transporte, 8 Finanzas/seguros/servicios, 9 Otros servicios.

Cada entidad vincula al núcleo rizomático existente sin modificarlo e incluye
código IAE para trazabilidad fiscal y generación de modelos AEAT.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date, datetime
from decimal import Decimal
from typing import Optional


class EstadoUnidadOperativa(str):
    ACTIVA = "ACTIVA"
    INACTIVA = "INACTIVA"


class EstadoOperacionSectorial(str):
    BORRADOR = "BORRADOR"
    CONFIRMADA = "CONFIRMADA"
    CONTABILIZADA = "CONTABILIZADA"
    CANCELADA = "CANCELADA"


@dataclass
class UnidadOperativaSectorial:
    """Unidad operativa de cualquier sector (establecimiento, obra, centro...)."""

    unidad_id: str
    nombre: str
    subdominio_iae_codigo: str
    direccion: Optional[str] = None
    municipio: Optional[str] = None
    codigo_postal: Optional[str] = None
    activo: bool = EstadoUnidadOperativa.ACTIVA

    def __post_init__(self) -> None:
        if not self.unidad_id:
            raise ValueError("unidad_id es obligatorio")
        if not self.nombre:
            raise ValueError("nombre es obligatorio")
        if not self.subdominio_iae_codigo:
            raise ValueError("subdominio_iae_codigo es obligatorio")


@dataclass
class LineaOperacionSectorial:
    """Línea de concepto de una operación sectorial."""

    linea_id: str
    operacion_id: str
    concepto: str
    cantidad_centimos: int = 0
    precio_unitario_centimos: int = 0
    tipo_iva_centimos: int = 2100

    @property
    def importe_base(self) -> Decimal:
        return Decimal(self.cantidad_centimos) * Decimal(self.precio_unitario_centimos) / Decimal(10000)

    @property
    def importe_iva(self) -> Decimal:
        return (self.importe_base * Decimal(self.tipo_iva_centimos)) / Decimal(10000)

    @property
    def importe_total(self) -> Decimal:
        return self.importe_base + self.importe_iva

    def __post_init__(self) -> None:
        if not self.linea_id:
            raise ValueError("linea_id es obligatorio")
        if not self.operacion_id:
            raise ValueError("operacion_id es obligatorio")
        if not self.concepto:
            raise ValueError("concepto es obligatorio")


@dataclass
class OperacionSectorial:
    """Operación de negocio de cualquier sector económico (IAE)."""

    operacion_id: str
    unidad_id: str
    tipo_operacion: str  # venta | compra | servicio | gasto | cobro | pago | etc.
    tercero_id: Optional[str] = None  # Tercero del núcleo (cliente/proveedor)
    fecha: Optional[date] = None
    importe_base_centimos: int = 0
    tipo_iva_centimos: int = 2100
    estado: str = EstadoOperacionSectorial.BORRADOR
    observaciones: str = ""

    @property
    def importe_base(self) -> Decimal:
        return Decimal(self.importe_base_centimos) / Decimal(100)

    @property
    def tipo_iva(self) -> Decimal:
        return Decimal(self.tipo_iva_centimos) / Decimal(100)

    @property
    def importe_iva(self) -> Decimal:
        return (self.importe_base * self.tipo_iva) / Decimal(100)

    @property
    def importe_total(self) -> Decimal:
        return self.importe_base + self.importe_iva

    def __post_init__(self) -> None:
        if not self.operacion_id:
            raise ValueError("operacion_id es obligatorio")
        if not self.unidad_id:
            raise ValueError("unidad_id es obligatorio")
        if not self.tipo_operacion:
            raise ValueError("tipo_operacion es obligatorio")
        if self.fecha is None:
            self.fecha = date.today()
        if self.importe_base_centimos < 0:
            raise ValueError("El importe base no puede ser negativo")
        if self.tipo_iva_centimos < 0:
            raise ValueError("El tipo IVA no puede ser negativo")


# =============================================================================
# Hecho económico sectorial genérico
# =============================================================================


@dataclass
class HechoEconomicoSectorial:
    """Envoltura sobre HechoEconomico del núcleo para cualquier operación sectorial."""

    hecho: "HechoEconomico"
    unidad_id: str
    subdominio_iae_codigo: str
    tipo_operacion_sectorial: str = ""

    def __post_init__(self) -> None:
        if not self.unidad_id:
            raise ValueError("unidad_id es obligatorio")
        if not self.subdominio_iae_codigo:
            raise ValueError("subdominio_iae_codigo es obligatorio")
