# -*- coding: utf-8 -*-
"""Endpoints de Proyecto — contenedor de obras (SISIC E1Proyecto)."""
from __future__ import annotations

from datetime import date
from decimal import Decimal
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel

from ...dominio.casos_uso.proyecto import (
    registrar_alta_proyecto,
    vincular_obra_a_proyecto,
    crear_version_proyecto,
)
from ...dominio.entidades.proyecto import (
    TipoProyecto, Proyecto, ProyectoVersion, ProyectoObra,
)
from ...dominio.servicios.nucleo import NucleoEpistemicoContable
from .auth import requerir_usuario, requerir_roles


router_proyecto = APIRouter(prefix="/proyectos", tags=["proyectos"])


class TipoProyectoIn(BaseModel):
    tipo_proyecto_id: str
    descripcion: str
    orden: int = 0
    activo: bool = True


class ProyectoIn(BaseModel):
    proyecto_id: str
    nombre: str
    tipo_proyecto_id: str
    cliente_id: str | None = None
    fecha_inicio: date | None = None
    fecha_fin_prevista: date | None = None
    fecha_fin_real: date | None = None
    costes_indirectos: float = 0.0
    gastos_generales: float = 0.0
    beneficio_industrial: float = 0.0
    iva: float = 0.0
    estado: str = "ACTIVO"
    observaciones: str = ""


class ProyectoVersionIn(BaseModel):
    version_id: str
    proyecto_id: str
    tipo_version_id: str
    descripcion_corta: str
    descripcion_larga: str = ""
    fecha_proyecto: date | None = None
    ambito_estudio: str | None = None
    afecta_a: str | None = None
    activo: bool = True


class ProyectoObraIn(BaseModel):
    proyecto_id: str
    obra_id: str
    orden: int = 0
    activo: bool = True


@router_proyecto.post("/tipos", status_code=201)
def crear_tipo_proyecto(
    entrada: TipoProyectoIn,
    usuario: dict = Depends(requerir_roles("admin")),
):
    tipo = TipoProyecto(
        tipo_proyecto_id=entrada.tipo_proyecto_id,
        descripcion=entrada.descripcion,
        orden=entrada.orden,
        activo=entrada.activo,
    )
    nucleo = NucleoEpistemicoContable()
    actor_id = usuario.get("usuario_id", "system")
    nucleo.registrar_actor(
        __import__("conta_rizoma4.conta_rizoma4.dominio.entidades.contables", fromlist=["Actor"]).Actor(
            actor_id=actor_id, nombre=actor_id, tipo="HUMANO",
            rol=__import__("conta_rizoma4.conta_rizoma4.dominio.entidades.contables", fromlist=["Rol"]).Rol.OPERARIO,
        ),
        ahora=__import__("datetime").datetime.now(),
    )
    return {"tipo_proyecto_id": tipo.tipo_proyecto_id, "descripcion": tipo.descripcion}


@router_proyecto.post("", status_code=201)
def crear_proyecto(
    entrada: ProyectoIn,
    usuario: dict = Depends(requerir_roles("admin")),
):
    proyecto = Proyecto(
        proyecto_id=entrada.proyecto_id,
        nombre=entrada.nombre,
        tipo_proyecto_id=entrada.tipo_proyecto_id,
        cliente_id=entrada.cliente_id,
        fecha_inicio=entrada.fecha_inicio,
        fecha_fin_prevista=entrada.fecha_fin_prevista,
        fecha_fin_real=entrada.fecha_fin_real,
        costes_indirectos=entrada.costes_indirectos,
        gastos_generales=entrada.gastos_generales,
        beneficio_industrial=entrada.beneficio_industrial,
        iva=entrada.iva,
        estado=entrada.estado,
        observaciones=entrada.observaciones,
    )
    actor_id = usuario.get("usuario_id", "system")
    nucleo = NucleoEpistemicoContable()
    resultado = registrar_alta_proyecto(nucleo=nucleo, proyecto=proyecto, actor_id=actor_id)
    return {
        "proyecto_id": resultado.proyecto.proyecto_id,
        "nombre": resultado.proyecto.nombre,
        "hecho_id": resultado.hecho_id,
    }


@router_proyecto.post("/obras", status_code=201)
def vincular_obra(
    entrada: ProyectoObraIn,
    usuario: dict = Depends(requerir_roles("admin")),
):
    actor_id = usuario.get("usuario_id", "system")
    nucleo = NucleoEpistemicoContable()
    resultado = vincular_obra_a_proyecto(
        nucleo=nucleo,
        proyecto_id=entrada.proyecto_id,
        obra_id=entrada.obra_id,
        orden=entrada.orden,
        actor_id=actor_id,
    )
    return {
        "proyecto_id": resultado.proyecto_id,
        "obra_id": resultado.obra_id,
        "hecho_id": resultado.hecho_id,
    }


@router_proyecto.post("/versiones", status_code=201)
def crear_version(
    entrada: ProyectoVersionIn,
    usuario: dict = Depends(requerir_roles("admin")),
):
    version = ProyectoVersion(
        version_id=entrada.version_id,
        proyecto_id=entrada.proyecto_id,
        tipo_version_id=entrada.tipo_version_id,
        descripcion_corta=entrada.descripcion_corta,
        descripcion_larga=entrada.descripcion_larga,
        fecha_proyecto=entrada.fecha_proyecto,
        ambito_estudio=entrada.ambito_estudio,
        afecta_a=entrada.afecta_a,
        activo=entrada.activo,
    )
    actor_id = usuario.get("usuario_id", "system")
    nucleo = NucleoEpistemicoContable()
    resultado = crear_version_proyecto(nucleo=nucleo, version=version, actor_id=actor_id)
    return {
        "version_id": resultado.version.version_id,
        "proyecto_id": resultado.version.proyecto_id,
        "hecho_id": resultado.hecho_id,
    }
