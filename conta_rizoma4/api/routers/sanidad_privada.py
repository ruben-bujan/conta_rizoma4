# -*- coding: utf-8 -*-
"""Endpoints de contabilidad automática del dominio Sanidad Privada (IAE no económico S)."""
from __future__ import annotations

from datetime import date
from decimal import Decimal
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel

from ...custodia.modelo import UnidadOperativaSectorial
from ...custodia.repositorios import (
    RepositorioLineaSanidadPrivada, RepositorioOperacionSanidadPrivada,
)
from ...dominio.casos_uso.sanidad_privada import emitir_operacion_sanidad_privada_contabilizada
from ...dominio.servicios.nucleo import NucleoEpistemicoContable
from .auth import requerir_usuario, requerir_roles


router_sanidad_privada = APIRouter(prefix="/sanidad_privada", tags=["sanidad_privada"])


class OperacionSanidadPrivadaIn(BaseModel):
    operacion_id: str
    nombre: str
    tipo_operacion: str = "servicio"
    tercero_id: str | None = None
    fecha: date | None = None
    importe_base_centimos: int = 0
    tipo_iva_centimos: int = 2100
    estado: str = "BORRADOR"
    observaciones: str | None = None


class ContabilizarSanidadPrivadaIn(BaseModel):
    arquetipo_id: str  # ARC-SAN-HOSPITALIZACION | ARC-SAN-GASTO | ARC-SAN-SUBVENCION


class LineaOut(BaseModel):
    cuenta: str
    debe: int = 0
    haber: int = 0


class ContabilizarSanidadPrivadaOut(BaseModel):
    operacion_id: str
    hecho_id: str
    asiento: dict


@router_sanidad_privada.post("/operaciones", status_code=201)
def crear_operacion(
    entrada: OperacionSanidadPrivadaIn,
    usuario: dict = Depends(requerir_roles("admin")),
):
    operacion = {
        "operacion_id": entrada.operacion_id,
        "nombre": entrada.nombre,
        "subdominio_iae_codigo": "S",
        "tipo_operacion": entrada.tipo_operacion,
        "tercero_id": entrada.tercero_id,
        "fecha": entrada.fecha,
        "importe_base_centimos": entrada.importe_base_centimos,
        "tipo_iva_centimos": entrada.tipo_iva_centimos,
        "estado": entrada.estado,
        "observaciones": entrada.observaciones,
        "arquetipo_id": None,
    }
    return RepositorioOperacionSanidadPrivada().crear(operacion)


@router_sanidad_privada.get("/operaciones")
def listar_operaciones(
    estado: str | None = None,
    usuario: dict = Depends(requerir_usuario),
):
    return RepositorioOperacionSanidadPrivada().listar(estado=estado)


@router_sanidad_privada.post("/operaciones/{operacion_id}/contabilizar", status_code=201)
def contabilizar(
    operacion_id: str,
    entrada: ContabilizarSanidadPrivadaIn,
    usuario: dict = Depends(requerir_roles("admin")),
):
    actor_id = usuario.get("usuario_id")
    if not actor_id:
        raise HTTPException(status_code=403, detail="Usuario sin identificador en el token")

    op_d = RepositorioOperacionSanidadPrivada().obtener(operacion_id)
    if op_d is None:
        raise HTTPException(status_code=404, detail="Operación de sanidad privada no encontrada")

    nucleo = NucleoEpistemicoContable()
    resultado = emitir_operacion_sanidad_privada_contabilizada(
        nucleo=nucleo,
        operacion_id=op_d["operacion_id"],
        nombre=op_d["nombre"],
        actor_id=actor_id,
        arquetipo_id=entrada.arquetipo_id,
        importe_base=Decimal(op_d["importe_base_centimos"]) / Decimal(100),
        tipo_iva=Decimal(op_d["tipo_iva_centimos"]) / Decimal(100),
        fecha=op_d["fecha"],
        tercero_id=op_d.get("tercero_id"),
        observaciones=op_d.get("observaciones"),
    )

    return ContabilizarSanidadPrivadaOut(
        operacion_id=resultado.operacion_id,
        hecho_id=resultado.hecho_id,
        asiento={
            "arquetipo_id": resultado.asiento_propuesto.arquetipo_id,
            "nombre_arquetipo": resultado.asiento_propuesto.nombre_arquetipo,
            "cuadra": resultado.asiento_propuesto.cuadra,
            "importe_total_debe": resultado.asiento_propuesto.importe_total_debe,
            "importe_total_haber": resultado.asiento_propuesto.importe_total_haber,
            "requiere_revision_humana": resultado.asiento_propuesto.requiere_revision_humana,
            "documento_requerido": resultado.asiento_propuesto.documento_requerido,
            "lineas": [
                LineaOut(cuenta=l.cuenta, debe=l.debe, haber=l.haber)
                for l in resultado.asiento_propuesto.lineas
            ],
        },
    )
