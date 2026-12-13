# -*- coding: utf-8 -*-
"""Endpoints de Clasificación jerárquica 8 niveles (SISIC 00003→0008T)."""
from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel

from ...dominio.casos_uso.clasificacion import (
    alta_nivel0, alta_nivel1, alta_nivel2, alta_nivel3,
    alta_nivel4, alta_nivel5, alta_nivel6, alta_nivel7,
    asignar_clasificacion_concepto,
)
from ...dominio.entidades.clasificacion import (
    Nivel0, Nivel1, Nivel2, Nivel3, Nivel4, Nivel5, Nivel6, Nivel7,
    ClasificacionConcepto,
)
from ...dominio.servicios.nucleo import NucleoEpistemicoContable
from .auth import requerir_usuario, requerir_roles


router_clasificacion = APIRouter(prefix="/clasificacion", tags=["clasificacion"])


class Nivel0In(BaseModel):
    id_reg: int
    descripcion: str
    clase: int = 0
    activo: bool = True


class Nivel1In(BaseModel):
    id_reg: int
    id_reg_n0: int
    descripcion: str
    clase: int = 0
    activo: bool = True


class Nivel2In(BaseModel):
    id_reg: int
    id_reg_n1: int
    descripcion: str
    clase: int = 0
    activo: bool = True


class Nivel3In(BaseModel):
    id_reg: int
    id_reg_n2: int
    descripcion: str
    clase: int = 0
    activo: bool = True


class Nivel4In(BaseModel):
    id_reg: int
    id_reg_n3: int
    descripcion: str
    clase: int = 0
    activo: bool = True


class Nivel5In(BaseModel):
    id_reg: int
    id_reg_n4: int
    descripcion: str
    clase: int = 0
    activo: bool = True


class Nivel6In(BaseModel):
    id_reg: int
    id_reg_n5: int
    descripcion: str
    clase: int = 0
    activo: bool = True


class Nivel7In(BaseModel):
    id_reg: int
    id_reg_n6: int
    descripcion: str
    clase: int = 0
    activo: bool = True


class ClasificacionConceptoIn(BaseModel):
    entidad_id: str
    tipo_entidad: str
    id_nivel0: int | None = None
    id_nivel1: int | None = None
    id_nivel2: int | None = None
    id_nivel3: int | None = None
    id_nivel4: int | None = None
    id_nivel5: int | None = None
    id_nivel6: int | None = None
    id_nivel7: int | None = None


@router_clasificacion.post("/nivel0", status_code=201)
def crear_nivel0(
    entrada: Nivel0In,
    usuario: dict = Depends(requerir_roles("admin")),
):
    nivel = Nivel0(
        id_reg=entrada.id_reg,
        descripcion=entrada.descripcion,
        clase=entrada.clase,
        activo=entrada.activo,
    )
    actor_id = usuario.get("usuario_id", "system")
    nucleo = NucleoEpistemicoContable()
    resultado = alta_nivel0(nucleo=nucleo, nivel=nivel, actor_id=actor_id)
    return {"nivel": 0, "id_reg": resultado.id_reg, "hecho_id": resultado.hecho_id}


@router_clasificacion.post("/nivel1", status_code=201)
def crear_nivel1(
    entrada: Nivel1In,
    usuario: dict = Depends(requerir_roles("admin")),
):
    nivel = Nivel1(
        id_reg=entrada.id_reg,
        id_reg_n0=entrada.id_reg_n0,
        descripcion=entrada.descripcion,
        clase=entrada.clase,
        activo=entrada.activo,
    )
    actor_id = usuario.get("usuario_id", "system")
    nucleo = NucleoEpistemicoContable()
    resultado = alta_nivel1(nucleo=nucleo, nivel=nivel, actor_id=actor_id)
    return {"nivel": 1, "id_reg": resultado.id_reg, "hecho_id": resultado.hecho_id}


@router_clasificacion.post("/nivel2", status_code=201)
def crear_nivel2(
    entrada: Nivel2In,
    usuario: dict = Depends(requerir_roles("admin")),
):
    nivel = Nivel2(
        id_reg=entrada.id_reg,
        id_reg_n1=entrada.id_reg_n1,
        descripcion=entrada.descripcion,
        clase=entrada.clase,
        activo=entrada.activo,
    )
    actor_id = usuario.get("usuario_id", "system")
    nucleo = NucleoEpistemicoContable()
    resultado = alta_nivel2(nucleo=nucleo, nivel=nivel, actor_id=actor_id)
    return {"nivel": 2, "id_reg": resultado.id_reg, "hecho_id": resultado.hecho_id}


@router_clasificacion.post("/nivel3", status_code=201)
def crear_nivel3(
    entrada: Nivel3In,
    usuario: dict = Depends(requerir_roles("admin")),
):
    nivel = Nivel3(
        id_reg=entrada.id_reg,
        id_reg_n2=entrada.id_reg_n2,
        descripcion=entrada.descripcion,
        clase=entrada.clase,
        activo=entrada.activo,
    )
    actor_id = usuario.get("usuario_id", "system")
    nucleo = NucleoEpistemicoContable()
    resultado = alta_nivel3(nucleo=nucleo, nivel=nivel, actor_id=actor_id)
    return {"nivel": 3, "id_reg": resultado.id_reg, "hecho_id": resultado.hecho_id}


@router_clasificacion.post("/nivel4", status_code=201)
def crear_nivel4(
    entrada: Nivel4In,
    usuario: dict = Depends(requerir_roles("admin")),
):
    nivel = Nivel4(
        id_reg=entrada.id_reg,
        id_reg_n3=entrada.id_reg_n3,
        descripcion=entrada.descripcion,
        clase=entrada.clase,
        activo=entrada.activo,
    )
    actor_id = usuario.get("usuario_id", "system")
    nucleo = NucleoEpistemicoContable()
    resultado = alta_nivel4(nucleo=nucleo, nivel=nivel, actor_id=actor_id)
    return {"nivel": 4, "id_reg": resultado.id_reg, "hecho_id": resultado.hecho_id}


@router_clasificacion.post("/nivel5", status_code=201)
def crear_nivel5(
    entrada: Nivel5In,
    usuario: dict = Depends(requerir_roles("admin")),
):
    nivel = Nivel5(
        id_reg=entrada.id_reg,
        id_reg_n4=entrada.id_reg_n4,
        descripcion=entrada.descripcion,
        clase=entrada.clase,
        activo=entrada.activo,
    )
    actor_id = usuario.get("usuario_id", "system")
    nucleo = NucleoEpistemicoContable()
    resultado = alta_nivel5(nucleo=nucleo, nivel=nivel, actor_id=actor_id)
    return {"nivel": 5, "id_reg": resultado.id_reg, "hecho_id": resultado.hecho_id}


@router_clasificacion.post("/nivel6", status_code=201)
def crear_nivel6(
    entrada: Nivel6In,
    usuario: dict = Depends(requerir_roles("admin")),
):
    nivel = Nivel6(
        id_reg=entrada.id_reg,
        id_reg_n5=entrada.id_reg_n5,
        descripcion=entrada.descripcion,
        clase=entrada.clase,
        activo=entrada.activo,
    )
    actor_id = usuario.get("usuario_id", "system")
    nucleo = NucleoEpistemicoContable()
    resultado = alta_nivel6(nucleo=nucleo, nivel=nivel, actor_id=actor_id)
    return {"nivel": 6, "id_reg": resultado.id_reg, "hecho_id": resultado.hecho_id}


@router_clasificacion.post("/nivel7", status_code=201)
def crear_nivel7(
    entrada: Nivel7In,
    usuario: dict = Depends(requerir_roles("admin")),
):
    nivel = Nivel7(
        id_reg=entrada.id_reg,
        id_reg_n6=entrada.id_reg_n6,
        descripcion=entrada.descripcion,
        clase=entrada.clase,
        activo=entrada.activo,
    )
    actor_id = usuario.get("usuario_id", "system")
    nucleo = NucleoEpistemicoContable()
    resultado = alta_nivel7(nucleo=nucleo, nivel=nivel, actor_id=actor_id)
    return {"nivel": 7, "id_reg": resultado.id_reg, "hecho_id": resultado.hecho_id}


@router_clasificacion.post("/asignar", status_code=201)
def asignar_clasificacion(
    entrada: ClasificacionConceptoIn,
    usuario: dict = Depends(requerir_roles("admin")),
):
    clasificacion = ClasificacionConcepto(
        entidad_id=entrada.entidad_id,
        tipo_entidad=entrada.tipo_entidad,
        id_nivel0=entrada.id_nivel0,
        id_nivel1=entrada.id_nivel1,
        id_nivel2=entrada.id_nivel2,
        id_nivel3=entrada.id_nivel3,
        id_nivel4=entrada.id_nivel4,
        id_nivel5=entrada.id_nivel5,
        id_nivel6=entrada.id_nivel6,
        id_nivel7=entrada.id_nivel7,
    )
    actor_id = usuario.get("usuario_id", "system")
    nucleo = NucleoEpistemicoContable()
    resultado = asignar_clasificacion_concepto(
        nucleo=nucleo, clasificacion=clasificacion, actor_id=actor_id
    )
    return {
        "entidad_id": resultado.entidad_id,
        "tipo_entidad": resultado.tipo_entidad,
        "hecho_id": resultado.hecho_id,
    }
