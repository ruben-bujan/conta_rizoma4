# -*- coding: utf-8 -*-
"""
Entidades de dominio de Organización — jerarquía jerarquizada (SISIC).
=======================================================================

Modela la jerarquía organizativa:
  Grupo → Central → Departamento → División → Área → Delegación

Basado en SISIC: AA0Grupo, AA1Central, AA2Departamento, AA3División,
AA4Área, AB1Delegación, AB2GrupoObra, AB0PuestoTrabajo.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Optional


@dataclass
class Grupo:
    """Grupo de empresas (SISIC AA0Grupo)."""

    grupo_id: str
    nombre: str
    composicion: str = ""
    activo: bool = True

    def __post_init__(self) -> None:
        if not self.grupo_id:
            raise ValueError("grupo_id es obligatorio")
        if not self.nombre:
            raise ValueError("nombre es obligatorio")


@dataclass
class Central:
    """Central contable/operativa dentro de un grupo (SISIC AA1Central)."""

    central_id: str
    grupo_id: str
    nombre: str
    id_dom_emp: Optional[str] = None
    activo: bool = True

    def __post_init__(self) -> None:
        if not self.central_id:
            raise ValueError("central_id es obligatorio")
        if not self.grupo_id:
            raise ValueError("grupo_id es obligatorio")
        if not self.nombre:
            raise ValueError("nombre es obligatorio")


@dataclass
class Departamento:
    """Departamento dentro de una central (SISIC AA2Departamento)."""

    departamento_id: str
    central_id: str
    nombre: str
    orden: int = 0
    activo: bool = True

    def __post_init__(self) -> None:
        if not self.departamento_id:
            raise ValueError("departamento_id es obligatorio")
        if not self.central_id:
            raise ValueError("central_id es obligatorio")
        if not self.nombre:
            raise ValueError("nombre es obligatorio")


@dataclass
class Division:
    """División dentro de un departamento (SISIC AA3División)."""

    division_id: str
    departamento_id: str
    nombre: str
    activo: bool = True

    def __post_init__(self) -> None:
        if not self.division_id:
            raise ValueError("division_id es obligatorio")
        if not self.departamento_id:
            raise ValueError("departamento_id es obligatorio")
        if not self.nombre:
            raise ValueError("nombre es obligatorio")


@dataclass
class Area:
    """Área dentro de una división (SISIC AA4Área)."""

    area_id: str
    division_id: str
    nombre: str
    activo: bool = True

    def __post_init__(self) -> None:
        if not self.area_id:
            raise ValueError("area_id es obligatorio")
        if not self.division_id:
            raise ValueError("division_id es obligatorio")
        if not self.nombre:
            raise ValueError("nombre es obligatorio")


@dataclass
class Delegacion:
    """Delegación dentro de un departamento (SISIC AB1Delegación)."""

    delegacion_id: str
    departamento_id: str
    id_dom_per_jur: Optional[str] = None
    nombre: str = ""
    activo: bool = True

    def __post_init__(self) -> None:
        if not self.delegacion_id:
            raise ValueError("delegacion_id es obligatorio")
        if not self.departamento_id:
            raise ValueError("departamento_id es obligatorio")
        if not self.nombre:
            raise ValueError("nombre es obligatorio")


@dataclass
class GrupoObra:
    """Grupo de obras dentro de una delegación (SISIC AB2GrupoObra)."""

    grupo_obra_id: str
    delegacion_id: str
    nombre: str
    activo: bool = True

    def __post_init__(self) -> None:
        if not self.grupo_obra_id:
            raise ValueError("grupo_obra_id es obligatorio")
        if not self.delegacion_id:
            raise ValueError("delegacion_id es obligatorio")
        if not self.nombre:
            raise ValueError("nombre es obligatorio")


@dataclass
class PuestoTrabajo:
    """Puesto de trabajo jerarquizado (SISIC AB0PuestoTrabajo)."""

    puesto_trabajo_id: str
    id_dom_per_jur: str
    id_fil_per_fis: str
    cargo: str
    telefono_directo: Optional[str] = None
    fax_particular: Optional[str] = None
    telefono_movil: Optional[str] = None
    activo: bool = True

    def __post_init__(self) -> None:
        if not self.puesto_trabajo_id:
            raise ValueError("puesto_trabajo_id es obligatorio")
        if not self.id_dom_per_jur:
            raise ValueError("id_dom_per_jur es obligatorio")
        if not self.id_fil_per_fis:
            raise ValueError("id_fil_per_fis es obligatorio")
        if not self.cargo:
            raise ValueError("cargo es obligatorio")


@dataclass
class ObraOrganizacion:
    """Vinculación Obra ← Área ← GrupoObra (SISIC CA0Obra-Organización)."""

    obra_organizacion_id: str
    obra_id: str
    area_id: Optional[str] = None
    grupo_obra_id: Optional[str] = None

    def __post_init__(self) -> None:
        if not self.obra_organizacion_id:
            raise ValueError("obra_organizacion_id es obligatorio")
        if not self.obra_id:
            raise ValueError("obra_id es obligatorio")
