# -*- coding: utf-8 -*-
"""
Entidades de programación por camino crítico (CPM/PERT).
=========================================================

Modela la red de actividades con duraciones, prelaciones y hitos para
cálculo de camino crítico, holguras y fechas temprano/tardío.

Cada actividad programada se vincula a una actividad contable existente
(obra, servicio, proyecto, etc.) a través de su actividad_id, permitiendo
correlacionar la programación con el presupuesto, las mediciones y los
certificados ya implementados.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date, datetime
from decimal import Decimal
from typing import Optional


class EstadoActividad(str):
    PROPUESTA = "PROPUESTA"
    PLANIFICADA = "PLANIFICADA"
    EN_EJECUCION = "EN_EJECUCION"
    TERMINADA = "TERMINADA"
    RETRASADA = "RETRASADA"
    CANCELADA = "CANCELADA"


class TipoPrelacion(str):
    FS = "FS"  # finish-to-start: origen debe terminar antes de que destino empiece
    SS = "SS"  # start-to-start: origen debe empezar antes de que destino empiece
    FF = "FF"  # finish-to-finish: origen debe terminar antes de que destino termine
    SF = "SF"  # start-to-finish: origen debe empezar antes de que destino termine


class TipoHito(str):
    INICIO = "INICIO"
    REVISION = "REVISION"
    ENTREGA = "ENTREGA"
    APROBACION = "APROBACION"
    CIERRE = "CIERRE"


class UnidadDuracion(str):
    HORAS = "HORAS"
    DIAS = "DIAS"
    MESES = "MESES"
    FECHA_A_FECHA = "FECHA_A_FECHA"


# =============================================================================
# Actividad programada
# =============================================================================


@dataclass
class ActividadProgramada:
    """
    Actividad de un plan con programación por camino crítico.

    Vincula a una actividad contable existente (obra, servicio, proyecto)
    mediante actividad_id para correlacionar programación con presupuesto,
    mediciones y certificados.
    """

    actividad_id: str
    nombre: str
    tipo_actividad: str = "servicio"  # obra | servicio | suministro | subcontrata | gestion | etc.
    subdominio_iae_codigo: str = "0"
    duracion_horas: Optional[int] = None  # duración en la unidad indicada
    duracion_unidad: str = UnidadDuracion.DIAS
    fecha_inicio_plan: Optional[date] = None
    fecha_fin_plan: Optional[date] = None
    fecha_inicio_real: Optional[date] = None
    fecha_fin_real: Optional[date] = None
    estado: str = EstadoActividad.PROPUESTA
    prioridad: int = 0

    # Campos calculados por el motor CPM (se sobrescriben en cada recálculo)
    es_critico: bool = False
    holgura_total: int = 0  # en horas
    holgura_libre: int = 0  # en horas
    fecha_inicio_temprano: Optional[date] = None  # ES
    fecha_fin_temprano: Optional[date] = None  # EF
    fecha_inicio_tardio: Optional[date] = None  # LS
    fecha_fin_tardia: Optional[date] = None  # LF

    observaciones: str = ""

    def __post_init__(self) -> None:
        if not self.actividad_id:
            raise ValueError("actividad_id es obligatorio")
        if not self.nombre:
            raise ValueError("nombre es obligatorio")
        if not self.subdominio_iae_codigo:
            raise ValueError("subdominio_iae_codigo es obligatorio")
        if self.duracion_unidad not in (
            UnidadDuracion.HORAS,
            UnidadDuracion.DIAS,
            UnidadDuracion.MESES,
            UnidadDuracion.FECHA_A_FECHA,
        ):
            raise ValueError(
                f"Unidad de duración no válida: {self.duracion_unidad}"
            )
        if self.prioridad < 0:
            raise ValueError("La prioridad no puede ser negativa")

    @property
    def duracion_dias(self) -> Optional[int]:
        """Convierte la duración a días según la unidad indicada."""
        if self.duracion_horas is None:
            return None
        if self.duracion_unidad == UnidadDuracion.HORAS:
            return max(1, round(self.duracion_horas / 8))
        if self.duracion_unidad == UnidadDuracion.DIAS:
            return self.duracion_horas
        if self.duracion_unidad == UnidadDuracion.MESES:
            return self.duracion_horas * 30
        return None


# =============================================================================
# Prelación entre actividades
# =============================================================================


@dataclass
class PrecedenciaActividad:
    """
    Dependencia entre dos actividades (arista del grafo dirigido acíclico).

    Define que la actividad_destino no puede comenzar (o terminar) hasta que
    la actividad_origen haya cumplido una condición según tipo_prelacion.
    """

    prelacion_id: str
    actividad_origen_id: str
    actividad_destino_id: str
    tipo_prelacion: str = TipoPrelacion.FS
    retardo_horas: int = 0  # lag entre origen y destino
    porcentaje_superposicion: int = 0  # 0-100, permite inicio paralelo parcial
    obligatoria: bool = True  # punto obligado de paso si True

    def __post_init__(self) -> None:
        if not self.prelacion_id:
            raise ValueError("prelacion_id es obligatorio")
        if not self.actividad_origen_id:
            raise ValueError("actividad_origen_id es obligatorio")
        if not self.actividad_destino_id:
            raise ValueError("actividad_destino_id es obligatorio")
        if self.tipo_prelacion not in (
            TipoPrelacion.FS,
            TipoPrelacion.SS,
            TipoPrelacion.FF,
            TipoPrelacion.SF,
        ):
            raise ValueError(f"Tipo de prelación no válido: {self.tipo_prelacion}")
        if self.actividad_origen_id == self.actividad_destino_id:
            raise ValueError("Una actividad no puede depender de sí misma")
        if not 0 <= self.porcentaje_superposicion <= 100:
            raise ValueError("El porcentaje de superposición debe estar entre 0 y 100")


# =============================================================================
# Hito / punto obligado de paso
# =============================================================================


@dataclass
class Hito:
    """
    Punto obligado de paso o hito del proyecto.

    Puede estar vinculado a una actividad o ser independiente. Marca
    hitos de control de avance (inicio, revisión, entrega, aprobación, cierre).
    """

    hito_id: str
    nombre: str
    actividad_id: Optional[str] = None
    tipo: str = TipoHito.REVISION
    fecha_planificada: Optional[date] = None
    fecha_real: Optional[date] = None
    critico: bool = False

    def __post_init__(self) -> None:
        if not self.hito_id:
            raise ValueError("hito_id es obligatorio")
        if not self.nombre:
            raise ValueError("nombre es obligatorio")
        if self.tipo not in (
            TipoHito.INICIO,
            TipoHito.REVISION,
            TipoHito.ENTREGA,
            TipoHito.APROBACION,
            TipoHito.CIERRE,
        ):
            raise ValueError(f"Tipo de hito no válido: {self.tipo}")


# =============================================================================
# Resultado del cálculo CPM
# =============================================================================


@dataclass
class ResultadoCPM:
    """Resultado del cálculo de camino crítico para una actividad."""

    actividad_id: str
    es_critico: bool
    holgura_total_horas: int
    holgura_libre_horas: int
    fecha_inicio_temprano: Optional[date]
    fecha_fin_temprano: Optional[date]
    fecha_inicio_tardio: Optional[date]
    fecha_fin_tardia: Optional[date]
    camino_critico_id: Optional[str] = None


@dataclass
class ResultadoCalculoCPM:
    """Resultado completo del cálculo de camino crítico."""

    actividades: list[ResultadoCPM]
    actividades_criticas: list[str]
    duracion_total_proyecto_horas: int
    fecha_fin_proyecto_temprano: Optional[date]
    ciclos_detectados: list[list[str]]
    calculado_en: datetime
