# -*- coding: utf-8 -*-
"""Endpoints de Organización — jerarquía Grupo→Central→Departamento→División→Área→Delegación (SISIC)."""
from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel

from ...dominio.casos_uso.organizacion import (
    alta_grupo, alta_central, alta_departamento, alta_division,
    alta_area, alta_delegacion, alta_grupo_obra,
    vincular_obra_a_organizacion,
)
from ...dominio.entidades.organizacion import (
    Grupo, Central, Departamento, Division, Area, Delegacion,
    GrupoObra, ObraOrganizacion,
)
from ...dominio.servicios.nucleo import NucleoEpistemicoContable
from .auth import requerir_usuario, requerir_roles


router_organizacion = APIRouter(prefix="/organizacion", tags=["organizacion"])


class GrupoIn(BaseModel):
    grupo_id: str
    nombre: str
    composicion: str = ""
    activo: bool = True


class CentralIn(BaseModel):
    central_id: str
    grupo_id: str
    nombre: str
    id_dom_emp: str | None = None
    activo: bool = True


class DepartamentoIn(BaseModel):
    departamento_id: str
    central_id: str
    nombre: str
    orden: int = 0
    activo: bool = True


class DivisionIn(BaseModel):
    division_id: str
    departamento_id: str
    nombre: str
    activo: bool = True


class AreaIn(BaseModel):
    area_id: str
    division_id: str
    nombre: str
    activo: bool = True


class DelegacionIn(BaseModel):
    delegacion_id: str
    departamento_id: str
    id_dom_per_jur: str | None = None
    nombre: str
    activo: bool = True


class GrupoObraIn(BaseModel):
    grupo_obra_id: str
    delegacion_id: str
    nombre: str
    activo: bool = True


class ObraOrganizacionIn(BaseModel):
    obra_id: str
    area_id: str | None = None
    grupo_obra_id: str | None = None


@router_organizacion.post("/grupos", status_code=201)
def crear_grupo(
    entrada: GrupoIn,
    usuario: dict = Depends(requerir_roles("admin")),
):
    grupo = Grupo(
        grupo_id=entrada.grupo_id,
        nombre=entrada.nombre,
        composicion=entrada.composicion,
        activo=entrada.activo,
    )
    actor_id = usuario.get("usuario_id", "system")
    nucleo = NucleoEpistemicoContable()
    resultado = alta_grupo(nucleo=nucleo, grupo=grupo, actor_id=actor_id)
    return {"grupo_id": resultado.grupo.grupo_id, "hecho_id": resultado.hecho_id}


@router_organizacion.post("/centrals", status_code=201)
def crear_central(
    entrada: CentralIn,
    usuario: dict = Depends(requerir_roles("admin")),
):
    central = Central(
        central_id=entrada.central_id,
        grupo_id=entrada.grupo_id,
        nombre=entrada.nombre,
        id_dom_emp=entrada.id_dom_emp,
        activo=entrada.activo,
    )
    actor_id = usuario.get("usuario_id", "system")
    nucleo = NucleoEpistemicoContable()
    resultado = alta_central(nucleo=nucleo, central=central, actor_id=actor_id)
    return {"central_id": resultado.central.central_id, "hecho_id": resultado.hecho_id}


@router_organizacion.post("/departamentos", status_code=201)
def crear_departamento(
    entrada: DepartamentoIn,
    usuario: dict = Depends(requerir_roles("admin")),
):
    depto = Departamento(
        departamento_id=entrada.departamento_id,
        central_id=entrada.central_id,
        nombre=entrada.nombre,
        orden=entrada.orden,
        activo=entrada.activo,
    )
    actor_id = usuario.get("usuario_id", "system")
    nucleo = NucleoEpistemicoContable()
    resultado = alta_departamento(nucleo=nucleo, departamento=depto, actor_id=actor_id)
    return {"departamento_id": resultado.departamento.departamento_id, "hecho_id": resultado.hecho_id}


@router_organizacion.post("/divisiones", status_code=201)
def crear_division(
    entrada: DivisionIn,
    usuario: dict = Depends(requerir_roles("admin")),
):
    div = Division(
        division_id=entrada.division_id,
        departamento_id=entrada.departamento_id,
        nombre=entrada.nombre,
        activo=entrada.activo,
    )
    actor_id = usuario.get("usuario_id", "system")
    nucleo = NucleoEpistemicoContable()
    resultado = alta_division(nucleo=nucleo, division=div, actor_id=actor_id)
    return {"division_id": resultado.division.division_id, "hecho_id": resultado.hecho_id}


@router_organizacion.post("/areas", status_code=201)
def crear_area(
    entrada: AreaIn,
    usuario: dict = Depends(requerir_roles("admin")),
):
    area = Area(
        area_id=entrada.area_id,
        division_id=entrada.division_id,
        nombre=entrada.nombre,
        activo=entrada.activo,
    )
    actor_id = usuario.get("usuario_id", "system")
    nucleo = NucleoEpistemicoContable()
    resultado = alta_area(nucleo=nucleo, area=area, actor_id=actor_id)
    return {"area_id": resultado.area.area_id, "hecho_id": resultado.hecho_id}


@router_organizacion.post("/delegaciones", status_code=201)
def crear_delegacion(
    entrada: DelegacionIn,
    usuario: dict = Depends(requerir_roles("admin")),
):
    delegacion = Delegacion(
        delegacion_id=entrada.delegacion_id,
        departamento_id=entrada.departamento_id,
        id_dom_per_jur=entrada.id_dom_per_jur,
        nombre=entrada.nombre,
        activo=entrada.activo,
    )
    actor_id = usuario.get("usuario_id", "system")
    nucleo = NucleoEpistemicoContable()
    resultado = alta_delegacion(nucleo=nucleo, delegacion=delegacion, actor_id=actor_id)
    return {"delegacion_id": resultado.delegacion.delegacion_id, "hecho_id": resultado.hecho_id}


@router_organizacion.post("/grupos-obra", status_code=201)
def crear_grupo_obra(
    entrada: GrupoObraIn,
    usuario: dict = Depends(requerir_roles("admin")),
):
    grupo_obra = GrupoObra(
        grupo_obra_id=entrada.grupo_obra_id,
        delegacion_id=entrada.delegacion_id,
        nombre=entrada.nombre,
        activo=entrada.activo,
    )
    actor_id = usuario.get("usuario_id", "system")
    nucleo = NucleoEpistemicoContable()
    resultado = alta_grupo_obra(nucleo=nucleo, grupo_obra=grupo_obra, actor_id=actor_id)
    return {"grupo_obra_id": resultado.grupo_obra.grupo_obra_id, "hecho_id": resultado.hecho_id}


@router_organizacion.post("/obras/vincular", status_code=201)
def vincular_obra_org(
    entrada: ObraOrganizacionIn,
    usuario: dict = Depends(requerir_roles("admin")),
):
    actor_id = usuario.get("usuario_id", "system")
    nucleo = NucleoEpistemicoContable()
    resultado = vincular_obra_a_organizacion(
        nucleo=nucleo,
        obra_id=entrada.obra_id,
        area_id=entrada.area_id,
        grupo_obra_id=entrada.grupo_obra_id,
        actor_id=actor_id,
    )
    return {
        "obra_id": resultado.obra_id,
        "area_id": resultado.area_id,
        "grupo_obra_id": resultado.grupo_obra_id,
        "hecho_id": resultado.hecho_id,
    }
