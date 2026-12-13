# -*- coding: utf-8 -*-
"""
Casos de uso de Clasificación jerárquica 8 niveles (SISIC 00003→0008T).
=======================================================================

Casos de uso para alta de niveles de clasificación (N0→N7) y asignación
de entidades a rutas de clasificación.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from typing import Optional

from ..entidades.clasificacion import (
    Nivel0, Nivel1, Nivel2, Nivel3, Nivel4, Nivel5, Nivel6, Nivel7,
    ClasificacionConcepto,
)
from ..entidades.contables import Actor, Rol
from ..entidades.economicas import (
    EntidadContable,
    FechaEconomica,
    HechoEconomico,
    EstadoEpistemologico,
    Magnitud,
)
from ..excepciones import ErrorDominio
from ..servicios.nucleo import NucleoEpistemicoContable


class ErrorClasificacion(ErrorDominio):
    """Error específico del dominio de clasificación."""


_NIVELES = {
    0: (Nivel0, "NIVEL0"),
    1: (Nivel1, "NIVEL1"),
    2: (Nivel2, "NIVEL2"),
    3: (Nivel3, "NIVEL3"),
    4: (Nivel4, "NIVEL4"),
    5: (Nivel5, "NIVEL5"),
    6: (Nivel6, "NIVEL6"),
    7: (Nivel7, "NIVEL7"),
}


@dataclass(frozen=True)
class ResultadoAltaNivel:
    nivel: int
    id_reg: int
    hecho_id: str


def _alta_nivel_generico(
    nucleo: NucleoEpistemicoContable,
    nivel: int,
    entidad,
    actor_id: str,
) -> ResultadoAltaNivel:
    if not nucleo:
        raise ErrorClasificacion("Núcleo contable es obligatorio")
    if nivel not in _NIVELES:
        raise ErrorClasificacion(f"Nivel {nivel} no válido (0-7)")
    ahora = datetime.now()
    tipo_clase, tipo_str = _NIVELES[nivel]
    try:
        nucleo.registrar_actor(
            Actor(actor_id=actor_id, nombre=actor_id, tipo="HUMANO", rol=Rol.OPERARIO),
            ahora=ahora,
        )
    except ErrorDominio:
        pass
    nucleo.registrar_entidad(
        EntidadContable(
            entidad_id=f"CLASIF_{tipo_str}_{entidad.id_reg}",
            nombre=entidad.descripcion,
            moneda="EUR",
        ),
        actor_id=actor_id,
        ahora=ahora,
    )
    hecho = HechoEconomico(
        hecho_id=f"HE-CLASIF-{tipo_str}-{entidad.id_reg}",
        entidad_id=f"CLASIF_{tipo_str}_{entidad.id_reg}",
        tipo="CLASIFICACION_NIVEL_ALTA",
        descripcion=f"Alta de clasificación N{nivel}: {entidad.descripcion}",
        ocurrido=FechaEconomica(tipo="EXACTA", inicio=ahora),
        conocido_en=ahora,
        registrado_en=ahora,
        estado_economico="ACTIVO",
        estado_epistemologico=EstadoEpistemologico.DECLARADO,
        partes=(),
        magnitudes=(),
        relaciones={
            "tipo": tipo_str,
            "nivel": str(nivel),
            "id_reg": str(entidad.id_reg),
            "clase": str(entidad.clase),
        },
    )
    nucleo.registrar_hecho(hecho, actor_id)
    return ResultadoAltaNivel(nivel=nivel, id_reg=entidad.id_reg, hecho_id=hecho.hecho_id)


def alta_nivel0(
    nucleo: NucleoEpistemicoContable, nivel: Nivel0, actor_id: str
) -> ResultadoAltaNivel:
    return _alta_nivel_generico(nucleo, 0, nivel, actor_id)


def alta_nivel1(
    nucleo: NucleoEpistemicoContable, nivel: Nivel1, actor_id: str
) -> ResultadoAltaNivel:
    return _alta_nivel_generico(nucleo, 1, nivel, actor_id)


def alta_nivel2(
    nucleo: NucleoEpistemicoContable, nivel: Nivel2, actor_id: str
) -> ResultadoAltaNivel:
    return _alta_nivel_generico(nucleo, 2, nivel, actor_id)


def alta_nivel3(
    nucleo: NucleoEpistemicoContable, nivel: Nivel3, actor_id: str
) -> ResultadoAltaNivel:
    return _alta_nivel_generico(nucleo, 3, nivel, actor_id)


def alta_nivel4(
    nucleo: NucleoEpistemicoContable, nivel: Nivel4, actor_id: str
) -> ResultadoAltaNivel:
    return _alta_nivel_generico(nucleo, 4, nivel, actor_id)


def alta_nivel5(
    nucleo: NucleoEpistemicoContable, nivel: Nivel5, actor_id: str
) -> ResultadoAltaNivel:
    return _alta_nivel_generico(nucleo, 5, nivel, actor_id)


def alta_nivel6(
    nucleo: NucleoEpistemicoContable, nivel: Nivel6, actor_id: str
) -> ResultadoAltaNivel:
    return _alta_nivel_generico(nucleo, 6, nivel, actor_id)


def alta_nivel7(
    nucleo: NucleoEpistemicoContable, nivel: Nivel7, actor_id: str
) -> ResultadoAltaNivel:
    return _alta_nivel_generico(nucleo, 7, nivel, actor_id)


@dataclass(frozen=True)
class ResultadoAsignarClasificacion:
    entidad_id: str
    tipo_entidad: str
    hecho_id: str


def asignar_clasificacion_concepto(
    nucleo: NucleoEpistemicoContable,
    clasificacion: ClasificacionConcepto,
    actor_id: str,
) -> ResultadoAsignarClasificacion:
    """Asigna una entidad a una ruta de clasificación completa (N0→N7)."""
    if not nucleo:
        raise ErrorClasificacion("Núcleo contable es obligatorio")
    ahora = datetime.now()
    try:
        nucleo.registrar_actor(
            Actor(actor_id=actor_id, nombre=actor_id, tipo="HUMANO", rol=Rol.OPERARIO),
            ahora=ahora,
        )
    except ErrorDominio:
        pass
    nucleo.registrar_entidad(
        EntidadContable(
            entidad_id=clasificacion.entidad_id,
            nombre=clasificacion.entidad_id,
            moneda="EUR",
        ),
        actor_id=actor_id,
        ahora=ahora,
    )
    hecho = HechoEconomico(
        hecho_id=f"HE-CLASIF-ASIG-{clasificacion.entidad_id}",
        entidad_id=clasificacion.entidad_id,
        tipo="CLASIFICACION_ASIGNACION",
        descripcion=f"Asignación de clasificación a {clasificacion.tipo_entidad}: {clasificacion.entidad_id}",
        ocurrido=FechaEconomica(tipo="EXACTA", inicio=ahora),
        conocido_en=ahora,
        registrado_en=ahora,
        estado_economico="CLASIFICADO",
        estado_epistemologico=EstadoEpistemologico.DECLARADO,
        partes=(),
        magnitudes=(),
        relaciones={
            "tipo_entidad": clasificacion.tipo_entidad,
            "nivel0": str(clasificacion.id_nivel0 or ""),
            "nivel1": str(clasificacion.id_nivel1 or ""),
            "nivel2": str(clasificacion.id_nivel2 or ""),
            "nivel3": str(clasificacion.id_nivel3 or ""),
            "nivel4": str(clasificacion.id_nivel4 or ""),
            "nivel5": str(clasificacion.id_nivel5 or ""),
            "nivel6": str(clasificacion.id_nivel6 or ""),
            "nivel7": str(clasificacion.id_nivel7 or ""),
        },
    )
    nucleo.registrar_hecho(hecho, actor_id)
    return ResultadoAsignarClasificacion(
        entidad_id=clasificacion.entidad_id,
        tipo_entidad=clasificacion.tipo_entidad,
        hecho_id=hecho.hecho_id,
    )
