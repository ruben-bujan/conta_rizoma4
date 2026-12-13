# -*- coding: utf-8 -*-
"""
Entidades operativas de Transporte — Dominio IAE División 7.
=============================================================

Entidades específicas del sector transporte y comunicaciones que vinculan al
núcleo rizomático existente sin modificarlo. Incluyen código IAE para
trazabilidad fiscal.
"""

from __future__ import annotations

from dataclasses import dataclass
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


class EstadoVehiculo(str):
    ACTIVO = "ACTIVO"
    BAJA = "BAJA"
    MANTENIMIENTO = "MANTENIMIENTO"


class EstadoConductor(str):
    ACTIVO = "ACTIVO"
    INACTIVO = "INACTIVO"
    BAJA = "BAJA"


class EstadoFlete(str):
    BORRADOR = "BORRADOR"
    EN_CURSO = "EN_CURSO"
    COMPLETADO = "COMPLETADO"
    FACTURADO = "FACTURADO"
    CANCELADO = "CANCELADO"


@dataclass
class Vehiculo:
    """Vehículo de la flota de transporte."""

    vehiculo_id: str
    matricula: str
    marca: Optional[str] = None
    modelo: Optional[str] = None
    tipo: Optional[str] = None  # "camion", "furgoneta", "remolque", etc.
    activo: bool = True
    subdominio_iae_codigo: str = "7"

    def __post_init__(self) -> None:
        if not self.vehiculo_id:
            raise ValueError("vehiculo_id es obligatorio")
        if not self.matricula:
            raise ValueError("matricula es obligatoria")


@dataclass
class Conductor:
    """Conductor de la empresa de transporte."""

    conductor_id: str
    nombre: str
    nif: Optional[str] = None
    licencia: Optional[str] = None  # tipo de carné
    activo: bool = True

    def __post_init__(self) -> None:
        if not self.conductor_id:
            raise ValueError("conductor_id es obligatorio")
        if not self.nombre:
            raise ValueError("nombre es obligatorio")


@dataclass
class Ruta:
    """Ruta de transporte entre origen y destino."""

    ruta_id: str
    origen: str
    destino: str
    distancia_km: Optional[Decimal] = None
    activo: bool = True

    def __post_init__(self) -> None:
        if not self.ruta_id:
            raise ValueError("ruta_id es obligatorio")
        if not self.origen:
            raise ValueError("origen es obligatorio")
        if not self.destino:
            raise ValueError("destino es obligatorio")


@dataclass
class Flete:
    """Servicio de transporte (flete) prestado a un cliente."""

    flete_id: str
    vehiculo_id: str
    conductor_id: str
    ruta_id: str
    cliente_id: str  # Tercero del núcleo (cliente)
    fecha_servicio: date
    importe_base: Decimal
    tipo_iva: Decimal = Decimal("21")
    estado: str = EstadoFlete.BORRADOR
    observaciones: str = ""

    @property
    def importe_iva(self) -> Decimal:
        return (self.importe_base * self.tipo_iva) / Decimal("100")

    @property
    def importe_total(self) -> Decimal:
        return self.importe_base + self.importe_iva

    def __post_init__(self) -> None:
        if not self.flete_id:
            raise ValueError("flete_id es obligatorio")
        if not self.vehiculo_id:
            raise ValueError("vehiculo_id es obligatorio")
        if not self.conductor_id:
            raise ValueError("conductor_id es obligatorio")
        if not self.ruta_id:
            raise ValueError("ruta_id es obligatorio")
        if not self.cliente_id:
            raise ValueError("cliente_id es obligatorio")
        if self.importe_base < 0:
            raise ValueError("El importe base no puede ser negativo")
        if self.tipo_iva < 0:
            raise ValueError("El tipo IVA no puede ser negativo")


# =============================================================================
# Hechos económicos de transporte
# =============================================================================


@dataclass
class HechoEconomicoTransporte:
    """Envoltura sobre HechoEconomico del núcleo para operaciones de transporte."""

    hecho: HechoEconomico
    ruta_id: str
    codigo_iae_division: str = "7"
    tipo_operacion_transporte: str = ""  # "servicio_transporte", "combustible", "peajes", etc.

    def __post_init__(self) -> None:
        if not self.ruta_id:
            raise ValueError("ruta_id es obligatorio")
