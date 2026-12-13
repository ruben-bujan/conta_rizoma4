# -*- coding: utf-8 -*-
"""
Entidades de clasificación jerárquica de 8 niveles (SISIC 00003→0008T).
=========================================================================

Modela la clasificación jerárquica de conceptos de negocio de 8 niveles
(N0 → N7), padre-hijo, utilizada para clasificar documentos, conceptos
contables, personas, obras, programas y cualquier entidad del sistema.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Optional


@dataclass
class Nivel0:
    """Nivel 0 — raíz de clasificación (ej. Documento, Sitio, PGC, CentroContable, Persona)."""

    id_reg: int
    descripcion: str
    clase: int = 0
    activo: bool = True


@dataclass
class Nivel1:
    """Nivel 1 — depende de Nivel0 (ej. Contable, NoContable)."""

    id_reg: int
    id_reg_n0: int
    descripcion: str
    clase: int = 0
    activo: bool = True


@dataclass
class Nivel2:
    """Nivel 2 — depende de Nivel1 (ej. Justificante, Compra, Tesoreria)."""

    id_reg: int
    id_reg_n1: int
    descripcion: str
    clase: int = 0
    activo: bool = True


@dataclass
class Nivel3:
    """Nivel 3 — depende de Nivel2 (ej. Compra, Oferta, Venta, Personal)."""

    id_reg: int
    id_reg_n2: int
    descripcion: str
    clase: int = 0
    activo: bool = True


@dataclass
class Nivel4:
    """Nivel 4 — depende de Nivel3 (ej. AEAT, Nomina, Gasto, LetraEmitida)."""

    id_reg: int
    id_reg_n3: int
    descripcion: str
    clase: int = 0
    activo: bool = True


@dataclass
class Nivel5:
    """Nivel 5 — depende de Nivel4 (ej. IVA, IRPF.Mensual, ITP, Centro de trabajo)."""

    id_reg: int
    id_reg_n4: int
    descripcion: str
    clase: int = 0
    activo: bool = True


@dataclass
class Nivel6:
    """Nivel 6 — depende de Nivel5 (ej. Tajo 1, Tajo x)."""

    id_reg: int
    id_reg_n5: int
    descripcion: str
    clase: int = 0
    activo: bool = True


@dataclass
class Nivel7:
    """Nivel 7 — depende de Nivel6 (nivel más granular, ej. Recinto 1)."""

    id_reg: int
    id_reg_n6: int
    descripcion: str
    clase: int = 0
    activo: bool = True


@dataclass
class ClasificacionConcepto:
    """
    Asigna una entidad de negocio a una ruta de clasificación completa
    (N0 → N7), permitiendo agrupar y filtrar por cualquier nivel.
    """

    entidad_id: str
    tipo_entidad: str  # "documento", "concepto_contable", "persona", "obra", "programa", etc.
    id_nivel0: Optional[int] = None
    id_nivel1: Optional[int] = None
    id_nivel2: Optional[int] = None
    id_nivel3: Optional[int] = None
    id_nivel4: Optional[int] = None
    id_nivel5: Optional[int] = None
    id_nivel6: Optional[int] = None
    id_nivel7: Optional[int] = None

    def __post_init__(self) -> None:
        if not self.entidad_id:
            raise ValueError("entidad_id es obligatorio")
        if not self.tipo_entidad:
            raise ValueError("tipo_entidad es obligatorio")
