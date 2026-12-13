# -*- coding: utf-8 -*-
"""Endpoints de Medición parametrizada — tipos de medición y fórmulas (SISIC 0404/0405)."""
from __future__ import annotations

from datetime import date
from decimal import Decimal
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel

from ...dominio.casos_uso.medicion_parametrizada import (
    alta_tipo_medicion, registrar_medicion_parametrizada,
)
from ...dominio.entidades.medicion_parametrizada import (
    TipoMedicion, MedicionParametrizada,
)
from ...dominio.servicios.nucleo import NucleoEpistemicoContable
from .auth import requerir_usuario, requerir_roles


router_medicion_param = APIRouter(prefix="/mediciones-parametrizadas", tags=["mediciones_parametrizadas"])


class TipoMedicionIn(BaseModel):
    tipo_medicion_id: str
    descripcion: str
    tipo_medicion_n1: str
    tipo_medicion_n2: str
    formula: str | None = None
    parametros: str | None = None
    activo: bool = True


class MedicionParametrizadaIn(BaseModel):
    medicion_id: str
    obra_id: str
    partida_id: str
    tipo_medicion_id: str
    fecha_medicion: date
    cantidad_base_centimos: int = 0
    valor_parametro_1: Decimal | None = None
    valor_parametro_2: Decimal | None = None
    valor_parametro_3: Decimal | None = None
    valor_parametro_4: Decimal | None = None
    valor_parametro_5: Decimal | None = None
    valor_parametro_6: Decimal | None = None
    valor_parametro_7: Decimal | None = None
    valor_parametro_8: Decimal | None = None
    valor_parametro_9: Decimal | None = None
    estado: str = "BORRADOR"
    observaciones: str = ""


@router_medicion_param.post("/tipos", status_code=201)
def crear_tipo_medicion(
    entrada: TipoMedicionIn,
    usuario: dict = Depends(requerir_roles("admin")),
):
    tipo = TipoMedicion(
        tipo_medicion_id=entrada.tipo_medicion_id,
        descripcion=entrada.descripcion,
        tipo_medicion_n1=entrada.tipo_medicion_n1,
        tipo_medicion_n2=entrada.tipo_medicion_n2,
        formula=entrada.formula,
        parametros=entrada.parametros,
        activo=entrada.activo,
    )
    actor_id = usuario.get("usuario_id", "system")
    nucleo = NucleoEpistemicoContable()
    resultado = alta_tipo_medicion(nucleo=nucleo, tipo_medicion=tipo, actor_id=actor_id)
    return {
        "tipo_medicion_id": resultado.tipo_medicion.tipo_medicion_id,
        "hecho_id": resultado.hecho_id,
    }


@router_medicion_param.post("", status_code=201)
def crear_medicion_parametrizada(
    entrada: MedicionParametrizadaIn,
    usuario: dict = Depends(requerir_roles("admin")),
):
    medicion = MedicionParametrizada(
        medicion_id=entrada.medicion_id,
        obra_id=entrada.obra_id,
        partida_id=entrada.partida_id,
        tipo_medicion_id=entrada.tipo_medicion_id,
        fecha_medicion=entrada.fecha_medicion,
        cantidad_base_centimos=entrada.cantidad_base_centimos,
        valor_parametro_1=entrada.valor_parametro_1,
        valor_parametro_2=entrada.valor_parametro_2,
        valor_parametro_3=entrada.valor_parametro_3,
        valor_parametro_4=entrada.valor_parametro_4,
        valor_parametro_5=entrada.valor_parametro_5,
        valor_parametro_6=entrada.valor_parametro_6,
        valor_parametro_7=entrada.valor_parametro_7,
        valor_parametro_8=entrada.valor_parametro_8,
        valor_parametro_9=entrada.valor_parametro_9,
        estado=entrada.estado,
        observaciones=entrada.observaciones,
    )
    actor_id = usuario.get("usuario_id", "system")
    nucleo = NucleoEpistemicoContable()
    resultado = registrar_medicion_parametrizada(
        nucleo=nucleo, medicion=medicion, actor_id=actor_id
    )
    return {
        "medicion_id": resultado.medicion.medicion_id,
        "hecho_id": resultado.hecho_id,
    }
