# -*- coding: utf-8 -*-
"""
Casos de uso de Proyecto — contenedor de obras (SISIC E1Proyecto).
==================================================================

Casos de uso para alta de proyecto, vinculación de obras a proyecto,
y gestión de versiones de proyecto.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date, datetime
from typing import Optional

from ..entidades.proyecto import (
    TipoProyecto,
    Proyecto,
    ProyectoVersion,
    ProyectoObra,
)
from ..entidades.contables import Actor, Rol, Autorizacion, EstadoDecision
from ..entidades.economicas import (
    EntidadContable,
    FechaEconomica,
    HechoEconomico,
    EstadoEpistemologico,
    Magnitud,
)
from ..excepciones import ErrorDominio
from ..servicios.nucleo import NucleoEpistemicoContable


class ErrorProyecto(ErrorDominio):
    """Error específico del dominio de proyecto."""


@dataclass(frozen=True)
class ResultadoAltaProyecto:
    proyecto: Proyecto
    hecho_id: str


def registrar_alta_proyecto(
    nucleo: NucleoEpistemicoContable,
    proyecto: Proyecto,
    actor_id: str,
) -> ResultadoAltaProyecto:
    """Da de alta un proyecto y registra su hecho económico en el núcleo."""
    if not nucleo:
        raise ErrorProyecto("Núcleo contable es obligatorio")

    try:
        nucleo.registrar_actor(
            Actor(actor_id=actor_id, nombre=actor_id, tipo="HUMANO", rol=Rol.OPERARIO),
            ahora=datetime.now(),
        )
    except ErrorDominio:
        pass  # Actor ya registrado
    nucleo.registrar_entidad(
        EntidadContable(
            entidad_id=proyecto.proyecto_id,
            nombre=proyecto.nombre,
            moneda="EUR",
        ),
        actor_id=actor_id,
        ahora=datetime.now(),
    )

    hecho = HechoEconomico(
        hecho_id=f"HE-PROY-{proyecto.proyecto_id}",
        entidad_id=proyecto.proyecto_id,
        tipo="PROYECTO_ALTA",
        descripcion=f"Alta de proyecto: {proyecto.nombre}",
        ocurrido=FechaEconomica(
            tipo="EXACTA",
            inicio=datetime.combine(proyecto.fecha_inicio or date.today(), datetime.min.time()),
        ),
        conocido_en=datetime.now(),
        registrado_en=datetime.now(),
        estado_economico="PRESUPUESTADO",
        estado_epistemologico=EstadoEpistemologico.DECLARADO,
        partes=(),
        magnitudes=(
            Magnitud(
                tipo="costes_indirectos",
                importe=int(proyecto.costes_indirectos * 10000),
                moneda="EUR",
            ),
            Magnitud(
                tipo="gastos_generales",
                importe=int(proyecto.gastos_generales * 10000),
                moneda="EUR",
            ),
            Magnitud(
                tipo="beneficio_industrial",
                importe=int(proyecto.beneficio_industrial * 10000),
                moneda="EUR",
            ),
            Magnitud(
                tipo="iva",
                importe=int(proyecto.iva * 10000),
                moneda="EUR",
            ),
        ),
        relaciones={
            "tipo_proyecto_id": proyecto.tipo_proyecto_id,
            "cliente_id": proyecto.cliente_id or "",
            "estado": proyecto.estado,
        },
    )

    nucleo.registrar_hecho(hecho, actor_id)

    return ResultadoAltaProyecto(proyecto=proyecto, hecho_id=hecho.hecho_id)


@dataclass(frozen=True)
class ResultadoVincularObra:
    proyecto_id: str
    obra_id: str
    hecho_id: str


def vincular_obra_a_proyecto(
    nucleo: NucleoEpistemicoContable,
    proyecto_id: str,
    obra_id: str,
    orden: int = 0,
    actor_id: str = "",
) -> ResultadoVincularObra:
    """Vincula una obra existente a un proyecto."""
    if not nucleo:
        raise ErrorProyecto("Núcleo contable es obligatorio")
    if not actor_id:
        raise ErrorProyecto("actor_id es obligatorio")

    try:
        nucleo.registrar_actor(
            Actor(actor_id=actor_id, nombre=actor_id, tipo="HUMANO", rol=Rol.OPERARIO),
            ahora=datetime.now(),
        )
    except ErrorDominio:
        pass

    hecho = HechoEconomico(
        hecho_id=f"HE-PROY-OBRA-{proyecto_id}-{obra_id}",
        entidad_id=proyecto_id,
        tipo="PROYECTO_OBRA_VINCULADA",
        descripcion=f"Obra {obra_id} vinculada al proyecto {proyecto_id}",
        ocurrido=FechaEconomica(tipo="EXACTA", inicio=datetime.now()),
        conocido_en=datetime.now(),
        registrado_en=datetime.now(),
        estado_economico="VINCULADA",
        estado_epistemologico=EstadoEpistemologico.DECLARADO,
        partes=(),
        magnitudes=(),
        relaciones={
            "proyecto_id": proyecto_id,
            "obra_id": obra_id,
            "orden": str(orden),
        },
    )

    nucleo.registrar_hecho(hecho, actor_id)

    return ResultadoVincularObra(
        proyecto_id=proyecto_id,
        obra_id=obra_id,
        hecho_id=hecho.hecho_id,
    )


@dataclass(frozen=True)
class ResultadoVersionProyecto:
    version: ProyectoVersion
    hecho_id: str


def crear_version_proyecto(
    nucleo: NucleoEpistemicoContable,
    version: ProyectoVersion,
    actor_id: str,
) -> ResultadoVersionProyecto:
    """Crea una nueva versión de un proyecto."""
    if not nucleo:
        raise ErrorProyecto("Núcleo contable es obligatorio")

    try:
        nucleo.registrar_actor(
            Actor(actor_id=actor_id, nombre=actor_id, tipo="HUMANO", rol=Rol.OPERARIO),
            ahora=datetime.now(),
        )
    except ErrorDominio:
        pass

    hecho = HechoEconomico(
        hecho_id=f"HE-PROY-VER-{version.version_id}",
        entidad_id=version.proyecto_id,
        tipo="PROYECTO_VERSION",
        descripcion=f"Versión {version.descripcion_corta} del proyecto {version.proyecto_id}",
        ocurrido=FechaEconomica(
            tipo="EXACTA",
            inicio=datetime.combine(version.fecha_proyecto or date.today(), datetime.min.time()),
        ),
        conocido_en=datetime.now(),
        registrado_en=datetime.now(),
        estado_economico="VERSIONADO",
        estado_epistemologico=EstadoEpistemologico.DECLARADO,
        partes=(),
        magnitudes=(),
        relaciones={
            "proyecto_id": version.proyecto_id,
            "tipo_version_id": version.tipo_version_id,
            "ambito_estudio": version.ambito_estudio or "",
        },
    )

    nucleo.registrar_hecho(hecho, actor_id)

    return ResultadoVersionProyecto(version=version, hecho_id=hecho.hecho_id)
