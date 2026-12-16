# -*- coding: utf-8 -*-
"""Endpoints de contabilidad automática del dominio Energía Renovable (IAE no económico R)."""
from __future__ import annotations

from datetime import date
from decimal import Decimal
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel

from ...custodia.modelo import UnidadOperativaSectorial
from ...custodia.repositorios import (
    RepositorioLineaEnergiaRenovable, RepositorioOperacionEnergiaRenovable,
)
from ...dominio.casos_uso.energia_renovable import emitir_operacion_energia_renovable_contabilizada
from ...dominio.servicios.nucleo import NucleoEpistemicoContable
from .auth import requerir_usuario, requerir_roles


router_energia_renovable = APIRouter(prefix="/energia_renovable", tags=["energia_renovable"])


class OperacionEnergiaRenovableIn(BaseModel):
    operacion_id: str
    nombre: str
    tipo_operacion: str = "servicio"
    tercero_id: str | None = None
    fecha: date | None = None
    importe_base_centimos: int = 0
    tipo_iva_centimos: int = 2100
    estado: str = "BORRADOR"
    observaciones: str | None = None


class ContabilizarEnergiaRenovableIn(BaseModel):
    arquetipo_id: str  # ARC-REN-ENERGIA | ARC-REN-INMOBILIZADO | ARC-REN-MANTENIMIENTO


class LineaOut(BaseModel):
    cuenta: str
    debe: int = 0
    haber: int = 0


class ContabilizarEnergiaRenovableOut(BaseModel):
    operacion_id: str
    hecho_id: str
    asiento: dict


@router_energia_renovable.post("/operaciones", status_code=201)
def crear_operacion(
    entrada: OperacionEnergiaRenovableIn,
    usuario: dict = Depends(requerir_roles("admin")),
):
    operacion = {
        "operacion_id": entrada.operacion_id,
        "nombre": entrada.nombre,
        "subdominio_iae_codigo": "R",
        "tipo_operacion": entrada.tipo_operacion,
        "tercero_id": entrada.tercero_id,
        "fecha": entrada.fecha,
        "importe_base_centimos": entrada.importe_base_centimos,
        "tipo_iva_centimos": entrada.tipo_iva_centimos,
        "estado": entrada.estado,
        "observaciones": entrada.observaciones,
        "arquetipo_id": None,
    }
    return RepositorioOperacionEnergiaRenovable().crear(operacion)


@router_energia_renovable.get("/operaciones")
def listar_operaciones(
    estado: str | None = None,
    usuario: dict = Depends(requerir_usuario),
):
    return RepositorioOperacionEnergiaRenovable().listar(estado=estado)


@router_energia_renovable.post("/operaciones/{operacion_id}/contabilizar", status_code=201)
def contabilizar(
    operacion_id: str,
    entrada: ContabilizarEnergiaRenovableIn,
    usuario: dict = Depends(requerir_roles("admin")),
):
    actor_id = usuario.get("usuario_id")
    if not actor_id:
        raise HTTPException(status_code=403, detail="Usuario sin identificador en el token")

    op_d = RepositorioOperacionEnergiaRenovable().obtener(operacion_id)
    if op_d is None:
        raise HTTPException(status_code=404, detail="Operación de energía renovable no encontrada")

    nucleo = NucleoEpistemicoContable()
    resultado = emitir_operacion_energia_renovable_contabilizada(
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

    return ContabilizarEnergiaRenovableOut(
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
