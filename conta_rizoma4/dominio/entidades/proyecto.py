# -*- coding: utf-8 -*-
"""
Entidades de dominio de Proyecto — contenedor de obras (SISIC E1Proyecto).
===========================================================================

Entidades específicas para agrupar múltiples obras bajo un proyecto,
con costes indirectos, gastos generales, beneficio industrial e IVA,
modelado sobre el SISIC (E1Proyecto, E2ProyectoVersión, EDProyecto-Versión).
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date
from typing import Optional


@dataclass
class TipoProyecto:
    """Tipo de proyecto (E0TipoProyecto en SISIC)."""

    tipo_proyecto_id: str
    descripcion: str
    orden: int = 0
    activo: bool = True


@dataclass
class Proyecto:
    """
    Proyecto que agrupa una o varias obras (SISIC E1Proyecto).

    Vincula obras bajo un mismo contrato/programa, con parámetros
    económicos compartidos (costes indirectos, gastos generales,
    beneficio industrial, IVA).
    """

    proyecto_id: str
    nombre: str
    tipo_proyecto_id: str
    cliente_id: Optional[str] = None  # Referencia a Tercero (cliente)
    fecha_inicio: Optional[date] = None
    fecha_fin_prevista: Optional[date] = None
    fecha_fin_real: Optional[date] = None
    costes_indirectos: float = 0.0      # porcentaje (ej. 0.06 = 6%)
    gastos_generales: float = 0.0       # porcentaje (ej. 0.17 = 17%)
    beneficio_industrial: float = 0.0   # porcentaje (ej. 0.06 = 6%)
    iva: float = 0.0                    # porcentaje (ej. 0.21 = 21%)
    estado: str = "ACTIVO"              # ACTIVO | SUSPENDIDO | CERRADO
    observaciones: str = ""

    def __post_init__(self) -> None:
        if not self.proyecto_id:
            raise ValueError("proyecto_id es obligatorio")
        if not self.nombre:
            raise ValueError("nombre es obligatorio")
        if not self.tipo_proyecto_id:
            raise ValueError("tipo_proyecto_id es obligatorio")


@dataclass
class ProyectoVersion:
    """Versión de un proyecto (SISIC EDProyecto-Versión / E2ProyectoVersión)."""

    version_id: str
    proyecto_id: str
    tipo_version_id: str
    descripcion_corta: str
    descripcion_larga: str = ""
    fecha_proyecto: Optional[date] = None
    ambito_estudio: Optional[str] = None
    afecta_a: Optional[str] = None
    activo: bool = True

    def __post_init__(self) -> None:
        if not self.version_id:
            raise ValueError("version_id es obligatorio")
        if not self.proyecto_id:
            raise ValueError("proyecto_id es obligatorio")
        if not self.tipo_version_id:
            raise ValueError("tipo_version_id es obligatorio")
        if not self.descripcion_corta:
            raise ValueError("descripcion_corta es obligatoria")


@dataclass
class ProyectoObra:
    """Vinculación Proyecto → Obra (una obra pertenece a un proyecto)."""

    proyecto_id: str
    obra_id: str
    orden: int = 0
    activo: bool = True

    def __post_init__(self) -> None:
        if not self.proyecto_id:
            raise ValueError("proyecto_id es obligatorio")
        if not self.obra_id:
            raise ValueError("obra_id es obligatorio")
