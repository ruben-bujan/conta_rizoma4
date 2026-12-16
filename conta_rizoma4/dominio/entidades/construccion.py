# -*- coding: utf-8 -*-
"""
Entidades operativas de Construcción — Dominio IAE División 5.
=============================================================

Entidades específicas del sector construcción que vinculan al núcleo
rizomático existente (EntidadContable, Tercero, HechoEconomico,
FechaEconomica, Magnitud, etc.) sin modificarlas.

Todas las entidades incluyen un campo `codigo_iae` para trazabilidad fiscal
y permitir la generación posterior de modelos AEAT (303, 200, 111, 349, 190)
agrupados por división/agrupación/grupo IAE.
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


class EstadoObra(str):
    """Estados del ciclo de vida de una obra."""

    PROPUESTA = "PROPUESTA"
    EN_EJECUCION = "EN_EJECUCION"
    SUSPENDIDA = "SUSPENDIDA"
    FINALIZADA = "FINALIZADA"
    CERRADA_CONTABLEMENTE = "CERRADA_CONTABLEMENTE"


class EstadoMedicion(str):
    """Estados de una medición de obra."""

    BORRADOR = "BORRADOR"
    REVISADA = "REVISADA"
    APROBADA = "APROBADA"
    CERTIFICADA = "CERTIFICADA"
    FACTURADA = "FACTURADA"


class EstadoCertificado(str):
    """Estados de un certificado de obra."""

    BORRADOR = "BORRADOR"
    EMITIDO = "EMITIDO"
    VISADO = "VISADO"
    APROBADO_POR_CLIENTE = "APROBADO_POR_CLIENTE"
    COBRADO = "COBRADO"


# =============================================================================
# Obra
# =============================================================================


@dataclass
class Obra:
    """
    Obra de construcción (edificación u obra civil).

    Vincula a EntidadContable para trazabilidad contable y almacena el
    código IAE de la división/subdivisión a la que pertenece para
    agrupación fiscal posterior.
    """

    obra_id: str
    nombre: str
    codigo_obra: str  # Clave interna de la obra
    expediente: Optional[str] = None
    cliente_id: Optional[str] = None  # Referencia a Tercero (cliente)
    subdominio_iae_codigo: str = "5"  # División IAE: 5 = Construcción
    fecha_inicio: Optional[date] = None
    fecha_fin_prevista: Optional[date] = None
    fecha_fin_real: Optional[date] = None
    presupuesto_total: Optional[Decimal] = None
    estado: str = EstadoObra.PROPUESTA
    notas: str = ""

    def __post_init__(self) -> None:
        if not self.obra_id:
            raise ValueError("obra_id es obligatorio")
        if not self.nombre:
            raise ValueError("nombre es obligatorio")
        if not self.codigo_obra:
            raise ValueError("codigo_obra es obligatorio")


# =============================================================================
# Partida de Presupuesto
# =============================================================================


@dataclass
class PartidaPresupuesto:
    """
    Partida de presupuesto de una actividad (obra, proyecto, servicio, etc.).

    Estructura jerárquica de capítulos (nivel 1 a 8) similar al modelo
    de INCIVSA pero sobre cuentas PGC existentes.
    """

    partida_id: str
    actividad_id: str
    codigo_capitulo: str  # Código jerárquico (ej. "1", "1.1", "1.1.1")
    descripcion: str
    unidad_medida: str  # "m2", "m3", "kg", "h", "u", etc.
    cantidad_presupuestada: Decimal = Decimal("0")
    precio_unitario_presupuesto: Decimal = Decimal("0")
    cantidad_ejecutada: Decimal = Decimal("0")
    estado: str = "PRESUPUESTADO"

    @property
    def importe_presupuestado(self) -> Decimal:
        return self.cantidad_presupuestada * self.precio_unitario_presupuesto

    @property
    def importe_ejecutado(self) -> Decimal:
        return self.cantidad_ejecutada * self.precio_unitario_presupuesto

    def __post_init__(self) -> None:
        if not self.partida_id:
            raise ValueError("partida_id es obligatorio")
        if not self.actividad_id:
            raise ValueError("actividad_id es obligatorio")
        if not self.codigo_capitulo:
            raise ValueError("codigo_capitulo es obligatorio")


# =============================================================================
# Medición
# =============================================================================


@dataclass
class Medicion:
    """
    Medición de avance de una actividad sobre una partida de presupuesto.

    Genera un HechoEconomico de tipo "MEDICION" en el núcleo rizomático.
    """

    medicion_id: str
    actividad_id: str
    partida_id: str
    cantidad_medida: Decimal
    fecha_medicion: date
    estado: str = EstadoMedicion.BORRADOR
    observaciones: str = ""

    def __post_init__(self) -> None:
        if not self.medicion_id:
            raise ValueError("medicion_id es obligatorio")
        if not self.actividad_id:
            raise ValueError("actividad_id es obligatorio")
        if not self.partida_id:
            raise ValueError("partida_id es obligatorio")
        if self.cantidad_medida < 0:
            raise ValueError("La cantidad medida no puede ser negativa")


# =============================================================================
# Certificado de Obra
# =============================================================================


@dataclass
class Certificado:
    """
    Certificado de avance de una actividad emitido al cliente.

    Genera un HechoEconomico de tipo "CERTIFICACION" y, al contabilizarse,
    aplica el arquetipo sectorial correspondiente según el tipo de
    operación (servicio, venta, alquiler, etc.).
    """

    certificado_id: str
    actividad_id: str
    numero_certificado: str
    fecha_emision: date
    importe_base: Decimal
    tipo_iva: Decimal
    fecha_vencimiento: Optional[date] = None
    estado: str = EstadoCertificado.BORRADOR
    motivo_no_facturacion: str = ""
    notas: str = ""

    @property
    def importe_iva(self) -> Decimal:
        return (self.importe_base * self.tipo_iva) / Decimal("100")

    @property
    def importe_total(self) -> Decimal:
        return self.importe_base + self.importe_iva

    def __post_init__(self) -> None:
        if not self.certificado_id:
            raise ValueError("certificado_id es obligatorio")
        if not self.actividad_id:
            raise ValueError("actividad_id es obligatorio")
        if not self.numero_certificado:
            raise ValueError("numero_certificado es obligatorio")
        if self.importe_base < 0:
            raise ValueError("El importe base no puede ser negativo")
        if self.tipo_iva < 0:
            raise ValueError("El tipo IVA no puede ser negativo")


# =============================================================================
# Subcontrata (vinculación a Tercero existente)
# =============================================================================


@dataclass
class Subcontrata:
    """
    Subcontrata de obra vinculada a un Tercero del núcleo.

    Permite agrupar proveedores por especialidad de construcción.
    """

    subcontrata_id: str
    tercero_id: str  # Referencia a Tercero del núcleo
    especialidad: str  # "albañilería", "fontanería", "electricidad", etc.
    fecha_contrato: Optional[date] = None
    activo: bool = True

    def __post_init__(self) -> None:
        if not self.subcontrata_id:
            raise ValueError("subcontrata_id es obligatorio")
        if not self.tercero_id:
            raise ValueError("tercero_id es obligatorio")
        if not self.especialidad:
            raise ValueError("especialidad es obligatorio")


# =============================================================================
# Hechos económicos de construcción
# =============================================================================


@dataclass
class HechoEconomicoConstruccion:
    """
    Envoltura sobre HechoEconomico del núcleo para operaciones de construcción.

    Añade el código IAE y la referencia a la obra para trazabilidad
    sectorial y fiscal.
    """

    hecho: HechoEconomico
    obra_id: str
    codigo_iae_division: str = "5"
    tipo_operacion_constructiva: str = ""  # "certificacion", "medicion", "compra_materiales", etc.

    def __post_init__(self) -> None:
        if not self.obra_id:
            raise ValueError("obra_id es obligatorio")
