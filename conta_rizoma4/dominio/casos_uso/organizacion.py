# -*- coding: utf-8 -*-
"""
Casos de uso de Organización — jerarquía Grupo→Central→Departamento→División→Área→Delegación (SISIC).
=====================================================================================================

Casos de uso para alta de entidades organizativas y vinculación de obras
a la estructura organizativa.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from typing import Optional

from ..entidades.organizacion import (
    Grupo, Central, Departamento, Division, Area, Delegacion,
    GrupoObra, PuestoTrabajo, ObraOrganizacion,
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


class ErrorOrganizacion(ErrorDominio):
    """Error específico del dominio de organización."""


def _registrar_entidad_nucleo(
    nucleo: NucleoEpistemicoContable,
    entidad_id: str,
    nombre: str,
    actor_id: str,
    tipo_entidad: str,
    ahora: datetime,
) -> None:
    """Registra actor y entidad en el núcleo si no existen."""
    try:
        nucleo.registrar_actor(
            Actor(actor_id=actor_id, nombre=actor_id, tipo="HUMANO", rol=Rol.OPERARIO),
            ahora=ahora,
        )
    except ErrorDominio:
        pass  # Actor ya registrado
    nucleo.registrar_entidad(
        EntidadContable(
            entidad_id=entidad_id,
            nombre=nombre,
            moneda="EUR",
        ),
        actor_id=actor_id,
        ahora=ahora,
    )


@dataclass(frozen=True)
class ResultadoAltaGrupo:
    grupo: Grupo
    hecho_id: str


def alta_grupo(
    nucleo: NucleoEpistemicoContable,
    grupo: Grupo,
    actor_id: str,
) -> ResultadoAltaGrupo:
    """Da de alta un Grupo organizativo."""
    if not nucleo:
        raise ErrorOrganizacion("Núcleo contable es obligatorio")
    ahora = datetime.now()
    try:
        nucleo.registrar_actor(
            Actor(actor_id=actor_id, nombre=actor_id, tipo="HUMANO", rol=Rol.OPERARIO),
            ahora=ahora,
        )
    except ErrorDominio:
        pass
    _registrar_entidad_nucleo(
        nucleo, grupo.grupo_id, grupo.nombre, actor_id, "GRUPO", ahora,
    )
    hecho = HechoEconomico(
        hecho_id=f"HE-ORG-GRUPO-{grupo.grupo_id}",
        entidad_id=grupo.grupo_id,
        tipo="ORG_GRUPO_ALTA",
        descripcion=f"Alta de grupo: {grupo.nombre}",
        ocurrido=FechaEconomica(tipo="EXACTA", inicio=ahora),
        conocido_en=ahora,
        registrado_en=ahora,
        estado_economico="ACTIVO",
        estado_epistemologico=EstadoEpistemologico.DECLARADO,
        partes=(),
        magnitudes=(),
        relaciones={"tipo": "grupo", "composicion": grupo.composicion},
    )
    nucleo.registrar_hecho(hecho, actor_id)
    return ResultadoAltaGrupo(grupo=grupo, hecho_id=hecho.hecho_id)


@dataclass(frozen=True)
class ResultadoAltaCentral:
    central: Central
    hecho_id: str


def alta_central(
    nucleo: NucleoEpistemicoContable,
    central: Central,
    actor_id: str,
) -> ResultadoAltaCentral:
    """Da de alta una Central dentro de un Grupo."""
    if not nucleo:
        raise ErrorOrganizacion("Núcleo contable es obligatorio")
    ahora = datetime.now()
    _registrar_entidad_nucleo(
        nucleo, central.central_id, central.nombre, actor_id, "CENTRAL", ahora,
    )
    hecho = HechoEconomico(
        hecho_id=f"HE-ORG-CENTRAL-{central.central_id}",
        entidad_id=central.central_id,
        tipo="ORG_CENTRAL_ALTA",
        descripcion=f"Alta de central: {central.nombre} (grupo {central.grupo_id})",
        ocurrido=FechaEconomica(tipo="EXACTA", inicio=ahora),
        conocido_en=ahora,
        registrado_en=ahora,
        estado_economico="ACTIVO",
        estado_epistemologico=EstadoEpistemologico.DECLARADO,
        partes=(),
        magnitudes=(),
        relaciones={
            "tipo": "central",
            "grupo_id": central.grupo_id,
            "id_dom_emp": central.id_dom_emp or "",
        },
    )
    nucleo.registrar_hecho(hecho, actor_id)
    return ResultadoAltaCentral(central=central, hecho_id=hecho.hecho_id)


@dataclass(frozen=True)
class ResultadoAltaDepartamento:
    departamento: Departamento
    hecho_id: str


def alta_departamento(
    nucleo: NucleoEpistemicoContable,
    departamento: Departamento,
    actor_id: str,
) -> ResultadoAltaDepartamento:
    """Da de alta un Departamento dentro de una Central."""
    if not nucleo:
        raise ErrorOrganizacion("Núcleo contable es obligatorio")
    ahora = datetime.now()
    _registrar_entidad_nucleo(
        nucleo, departamento.departamento_id, departamento.nombre, actor_id, "DEPARTAMENTO", ahora,
    )
    hecho = HechoEconomico(
        hecho_id=f"HE-ORG-DEPTO-{departamento.departamento_id}",
        entidad_id=departamento.departamento_id,
        tipo="ORG_DEPARTAMENTO_ALTA",
        descripcion=f"Alta de departamento: {departamento.nombre} (central {departamento.central_id})",
        ocurrido=FechaEconomica(tipo="EXACTA", inicio=ahora),
        conocido_en=ahora,
        registrado_en=ahora,
        estado_economico="ACTIVO",
        estado_epistemologico=EstadoEpistemologico.DECLARADO,
        partes=(),
        magnitudes=(),
        relaciones={
            "tipo": "departamento",
            "central_id": departamento.central_id,
            "orden": str(departamento.orden),
        },
    )
    nucleo.registrar_hecho(hecho, actor_id)
    return ResultadoAltaDepartamento(departamento=departamento, hecho_id=hecho.hecho_id)


@dataclass(frozen=True)
class ResultadoAltaDivision:
    division: Division
    hecho_id: str


def alta_division(
    nucleo: NucleoEpistemicoContable,
    division: Division,
    actor_id: str,
) -> ResultadoAltaDivision:
    """Da de alta una División dentro de un Departamento."""
    if not nucleo:
        raise ErrorOrganizacion("Núcleo contable es obligatorio")
    ahora = datetime.now()
    _registrar_entidad_nucleo(
        nucleo, division.division_id, division.nombre, actor_id, "DIVISION", ahora,
    )
    hecho = HechoEconomico(
        hecho_id=f"HE-ORG-DIV-{division.division_id}",
        entidad_id=division.division_id,
        tipo="ORG_DIVISION_ALTA",
        descripcion=f"Alta de división: {division.nombre} (departamento {division.departamento_id})",
        ocurrido=FechaEconomica(tipo="EXACTA", inicio=ahora),
        conocido_en=ahora,
        registrado_en=ahora,
        estado_economico="ACTIVO",
        estado_epistemologico=EstadoEpistemologico.DECLARADO,
        partes=(),
        magnitudes=(),
        relaciones={"tipo": "division", "departamento_id": division.departamento_id},
    )
    nucleo.registrar_hecho(hecho, actor_id)
    return ResultadoAltaDivision(division=division, hecho_id=hecho.hecho_id)


@dataclass(frozen=True)
class ResultadoAltaArea:
    area: Area
    hecho_id: str


def alta_area(
    nucleo: NucleoEpistemicoContable,
    area: Area,
    actor_id: str,
) -> ResultadoAltaArea:
    """Da de alta un Área dentro de una División."""
    if not nucleo:
        raise ErrorOrganizacion("Núcleo contable es obligatorio")
    ahora = datetime.now()
    _registrar_entidad_nucleo(
        nucleo, area.area_id, area.nombre, actor_id, "AREA", ahora,
    )
    hecho = HechoEconomico(
        hecho_id=f"HE-ORG-AREA-{area.area_id}",
        entidad_id=area.area_id,
        tipo="ORG_AREA_ALTA",
        descripcion=f"Alta de área: {area.nombre} (división {area.division_id})",
        ocurrido=FechaEconomica(tipo="EXACTA", inicio=ahora),
        conocido_en=ahora,
        registrado_en=ahora,
        estado_economico="ACTIVO",
        estado_epistemologico=EstadoEpistemologico.DECLARADO,
        partes=(),
        magnitudes=(),
        relaciones={"tipo": "area", "division_id": area.division_id},
    )
    nucleo.registrar_hecho(hecho, actor_id)
    return ResultadoAltaArea(area=area, hecho_id=hecho.hecho_id)


@dataclass(frozen=True)
class ResultadoAltaDelegacion:
    delegacion: Delegacion
    hecho_id: str


def alta_delegacion(
    nucleo: NucleoEpistemicoContable,
    delegacion: Delegacion,
    actor_id: str,
) -> ResultadoAltaDelegacion:
    """Da de alta una Delegación dentro de un Departamento."""
    if not nucleo:
        raise ErrorOrganizacion("Núcleo contable es obligatorio")
    ahora = datetime.now()
    _registrar_entidad_nucleo(
        nucleo, delegacion.delegacion_id, delegacion.nombre, actor_id, "DELEGACION", ahora,
    )
    hecho = HechoEconomico(
        hecho_id=f"HE-ORG-DELEG-{delegacion.delegacion_id}",
        entidad_id=delegacion.delegacion_id,
        tipo="ORG_DELEGACION_ALTA",
        descripcion=f"Alta de delegación: {delegacion.nombre} (departamento {delegacion.departamento_id})",
        ocurrido=FechaEconomica(tipo="EXACTA", inicio=ahora),
        conocido_en=ahora,
        registrado_en=ahora,
        estado_economico="ACTIVO",
        estado_epistemologico=EstadoEpistemologico.DECLARADO,
        partes=(),
        magnitudes=(),
        relaciones={
            "tipo": "delegacion",
            "departamento_id": delegacion.departamento_id,
            "id_dom_per_jur": delegacion.id_dom_per_jur or "",
        },
    )
    nucleo.registrar_hecho(hecho, actor_id)
    return ResultadoAltaDelegacion(delegacion=delegacion, hecho_id=hecho.hecho_id)


@dataclass(frozen=True)
class ResultadoAltaGrupoObra:
    grupo_obra: GrupoObra
    hecho_id: str


def alta_grupo_obra(
    nucleo: NucleoEpistemicoContable,
    grupo_obra: GrupoObra,
    actor_id: str,
) -> ResultadoAltaGrupoObra:
    """Da de alta un Grupo de Obras dentro de una Delegación."""
    if not nucleo:
        raise ErrorOrganizacion("Núcleo contable es obligatorio")
    ahora = datetime.now()
    _registrar_entidad_nucleo(
        nucleo, grupo_obra.grupo_obra_id, grupo_obra.nombre, actor_id, "GRUPO_OBRA", ahora,
    )
    hecho = HechoEconomico(
        hecho_id=f"HE-ORG-GRUPOOBRA-{grupo_obra.grupo_obra_id}",
        entidad_id=grupo_obra.grupo_obra_id,
        tipo="ORG_GRUPO_OBRA_ALTA",
        descripcion=f"Alta de grupo de obra: {grupo_obra.nombre} (delegación {grupo_obra.delegacion_id})",
        ocurrido=FechaEconomica(tipo="EXACTA", inicio=ahora),
        conocido_en=ahora,
        registrado_en=ahora,
        estado_economico="ACTIVO",
        estado_epistemologico=EstadoEpistemologico.DECLARADO,
        partes=(),
        magnitudes=(),
        relaciones={"tipo": "grupo_obra", "delegacion_id": grupo_obra.delegacion_id},
    )
    nucleo.registrar_hecho(hecho, actor_id)
    return ResultadoAltaGrupoObra(grupo_obra=grupo_obra, hecho_id=hecho.hecho_id)


@dataclass(frozen=True)
class ResultadoVincularObraOrganizacion:
    obra_id: str
    area_id: Optional[str]
    grupo_obra_id: Optional[str]
    hecho_id: str


def vincular_obra_a_organizacion(
    nucleo: NucleoEpistemicoContable,
    obra_id: str,
    area_id: Optional[str],
    grupo_obra_id: Optional[str],
    actor_id: str,
) -> ResultadoVincularObraOrganizacion:
    """Vincula una obra a un Área y/o Grupo de Obra de la organización."""
    if not nucleo:
        raise ErrorOrganizacion("Núcleo contable es obligatorio")
    if not area_id and not grupo_obra_id:
        raise ErrorOrganizacion("Se debe especificar al menos area_id o grupo_obra_id")
    ahora = datetime.now()
    try:
        nucleo.registrar_actor(
            Actor(actor_id=actor_id, nombre=actor_id, tipo="HUMANO", rol=Rol.OPERARIO),
            ahora=ahora,
        )
    except ErrorDominio:
        pass
    _registrar_entidad_nucleo(
        nucleo, obra_id, f"Obra {obra_id}", actor_id, "OBRA", ahora,
    )
    hecho = HechoEconomico(
        hecho_id=f"HE-ORG-OBRA-ORG-{obra_id}",
        entidad_id=obra_id,
        tipo="ORG_OBRA_VINCULADA",
        descripcion=f"Obra {obra_id} vinculada a organización",
        ocurrido=FechaEconomica(tipo="EXACTA", inicio=ahora),
        conocido_en=ahora,
        registrado_en=ahora,
        estado_economico="VINCULADA",
        estado_epistemologico=EstadoEpistemologico.DECLARADO,
        partes=(),
        magnitudes=(),
        relaciones={
            "tipo": "obra_organizacion",
            "obra_id": obra_id,
            "area_id": area_id or "",
            "grupo_obra_id": grupo_obra_id or "",
        },
    )
    nucleo.registrar_hecho(hecho, actor_id)
    return ResultadoVincularObraOrganizacion(
        obra_id=obra_id,
        area_id=area_id,
        grupo_obra_id=grupo_obra_id,
        hecho_id=hecho.hecho_id,
    )
