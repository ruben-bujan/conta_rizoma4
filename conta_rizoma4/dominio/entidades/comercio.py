# -*- coding: utf-8 -*-
"""
Entidades operativas de Comercio — Dominio IAE División 6.
============================================================

Entidades específicas del sector comercio que vinculan al núcleo rizomático
existente sin modificarlo. Incluyen código IAE para trazabilidad fiscal y
generación de modelos AEAT agrupados por división/agrupación/grupo IAE.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date, datetime
from decimal import Decimal
from typing import Optional

from ..entidades.contables import Actor, EstadoRepresentacion
from ..entidades.economicas import (
    EntidadContable,
    FechaEconomica,
    HechoEconomico,
    EstadoEpistemologico,
    Magnitud,
    Tercero,
)
from ..iae.estructura_iae import SubdominioIAE


class EstadoPedido(str):
    BORRADOR = "BORRADOR"
    CONFIRMADO = "CONFIRMADO"
    ENTREGADO = "ENTREGADO"
    FACTURADO = "FACTURADO"
    CANCELADO = "CANCELADO"


class EstadoAlbaran(str):
    BORRADOR = "BORRADOR"
    ENTREGADO = "ENTREGADO"
    FACTURADO = "FACTURADO"


@dataclass
class Establecimiento:
    """Punto de venta o local comercial de la empresa."""

    establecimiento_id: str
    nombre: str
    direccion: Optional[str] = None
    municipio: Optional[str] = None
    codigo_postal: Optional[str] = None
    activo: bool = True
    subdominio_iae_codigo: str = "6"

    def __post_init__(self) -> None:
        if not self.establecimiento_id:
            raise ValueError("establecimiento_id es obligatorio")
        if not self.nombre:
            raise ValueError("nombre es obligatorio")


@dataclass
class LineaPedido:
    """Línea de un pedido de venta/compra."""

    linea_id: str
    producto: str
    cantidad: Decimal
    precio_unitario: Decimal
    tipo_iva: Decimal = Decimal("21")

    @property
    def importe_base(self) -> Decimal:
        return self.cantidad * self.precio_unitario

    @property
    def importe_iva(self) -> Decimal:
        return (self.importe_base * self.tipo_iva) / Decimal("100")

    @property
    def importe_total(self) -> Decimal:
        return self.importe_base + self.importe_iva

    def __post_init__(self) -> None:
        if not self.linea_id:
            raise ValueError("linea_id es obligatorio")
        if not self.producto:
            raise ValueError("producto es obligatorio")
        if self.cantidad < 0:
            raise ValueError("La cantidad no puede ser negativa")
        if self.precio_unitario < 0:
            raise ValueError("El precio unitario no puede ser negativo")


@dataclass
class Pedido:
    """Pedido de venta de mercaderías (cliente) o compra (proveedor)."""

    pedido_id: str
    establecimiento_id: str
    tercero_id: str  # cliente o proveedor (Tercero del núcleo)
    tipo: str  # "VENTA" | "COMPRA"
    fecha_pedido: date
    lineas: tuple[LineaPedido, ...] = ()
    estado: str = EstadoPedido.BORRADOR
    observaciones: str = ""

    @property
    def importe_base_total(self) -> Decimal:
        return sum(l.importe_base for l in self.lineas)

    @property
    def importe_iva_total(self) -> Decimal:
        return sum(l.importe_iva for l in self.lineas)

    @property
    def importe_total(self) -> Decimal:
        return sum(l.importe_total for l in self.lineas)

    def __post_init__(self) -> None:
        if not self.pedido_id:
            raise ValueError("pedido_id es obligatorio")
        if not self.establecimiento_id:
            raise ValueError("establecimiento_id es obligatorio")
        if not self.tercero_id:
            raise ValueError("tercero_id es obligatorio")
        if self.tipo not in ("VENTA", "COMPRA"):
            raise ValueError("tipo debe ser VENTA o COMPRA")


@dataclass
class Albaran:
    """Albarán de entrega generado a partir de un pedido."""

    albaran_id: str
    pedido_id: str
    establecimiento_id: str
    cliente_id: str
    fecha_emision: date
    importe_base: Decimal
    tipo_iva: Decimal
    estado: str = EstadoAlbaran.BORRADOR
    observaciones: str = ""

    @property
    def importe_iva(self) -> Decimal:
        return (self.importe_base * self.tipo_iva) / Decimal("100")

    @property
    def importe_total(self) -> Decimal:
        return self.importe_base + self.importe_iva

    def __post_init__(self) -> None:
        if not self.albaran_id:
            raise ValueError("albaran_id es obligatorio")
        if not self.pedido_id:
            raise ValueError("pedido_id es obligatorio")
        if not self.establecimiento_id:
            raise ValueError("establecimiento_id es obligatorio")
        if not self.cliente_id:
            raise ValueError("cliente_id es obligatorio")
        if self.importe_base < 0:
            raise ValueError("El importe base no puede ser negativo")
        if self.tipo_iva < 0:
            raise ValueError("El tipo IVA no puede ser negativo")


# =============================================================================
# Hechos económicos de comercio
# =============================================================================


@dataclass
class HechoEconomicoComercio:
    """Envoltura sobre HechoEconomico del núcleo para operaciones de comercio."""

    hecho: HechoEconomico
    establecimiento_id: str
    codigo_iae_division: str = "6"
    tipo_operacion_comercial: str = ""  # "venta", "compra", "devolucion_venta", etc.

    def __post_init__(self) -> None:
        if not self.establecimiento_id:
            raise ValueError("establecimiento_id es obligatorio")
