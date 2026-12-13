# -*- coding: utf-8 -*-
"""Endpoints de contabilidad automática del dominio Otras manufactureras (IAE División 4)."""
from __future__ import annotations

from datetime import date
from decimal import Decimal
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel

from ...custodia.repositorios import (
    RepositorioLineaOtrasManufactureras, RepositorioOperacionOtrasManufactureras,
)
from ...dominio.casos_uso.otras_manufactureras import emitir_operacion_otras_manufactureras_contabilizada
from ...dominio.servicios.nucleo import NucleoEpistemicoContable
from .auth import requerir_usuario, requerir_roles


router_otras_manufactureras = APIRouter(prefix="/otras_manufactureras", tags=["otras_manufactureras"])


class OperacionOtrasManufacturerasIn(BaseModel):
    operacion_id: str
    nombre: str
    tipo_operacion: str = "venta"
    tercero_id: str | None = None
    fecha: date | None = None
    importe_base_centimos: int = 0
    tipo_iva_centimos: int = 2100
    estado: str = "BORRADOR"
    observaciones: str | None = None


class ContabilizarOtrasManufacturerasIn(BaseModel):
    arquetipo_id: str  # ARC-OTRAS-VENTA | ARC-OTRAS-COMPRA | ARC-OTRAS-COBRACLIENTE | ARC-OTRAS-PAGOPROVEEDOR


class LineaOut(BaseModel):
    cuenta: str
    debe: int = 0
    haber: int = 0


class ContabilizarOtrasManufacturerasOut(BaseModel):
    operacion_id: str
    hecho_id: str
    asiento: dict


@router_otras_manufactureras.post("/operaciones", status_code=201)
def crear_operacion(
    entrada: OperacionOtrasManufacturerasIn,
    usuario: dict = Depends(requerir_roles("admin")),
):
    operacion = {
        "operacion_id": entrada.operacion_id,
        "nombre": entrada.nombre,
        "subdominio_iae_codigo": "4",
        "tipo_operacion": entrada.tipo_operacion,
        "tercero_id": entrada.tercero_id,
        "fecha": entrada.fecha,
        "importe_base_centimos": entrada.importe_base_centimos,
        "tipo_iva_centimos": entrada.tipo_iva_centimos,
        "estado": entrada.estado,
        "observaciones": entrada.observaciones,
        "arquetipo_id": None,
    }
    return RepositorioOperacionOtrasManufactureras().crear(operacion)


@router_otras_manufactureras.get("/operaciones")
def listar_operaciones(
    estado: str | None = None,
    usuario: dict = Depends(requerir_usuario),
):
    return RepositorioOperacionOtrasManufactureras().listar(estado=estado)


@router_otras_manufactureras.post("/operaciones/{operacion_id}/contabilizar", status_code=201)
def contabilizar(
    operacion_id: str,
    entrada: ContabilizarOtrasManufacturerasIn,
    usuario: dict = Depends(requerir_roles("admin")),
):
    actor_id = usuario.get("usuario_id")
    if not actor_id:
        raise HTTPException(status_code=403, detail="Usuario sin identificador en el token")

    op_d = RepositorioOperacionOtrasManufactureras().obtener(operacion_id)
    if op_d is None:
        raise HTTPException(status_code=404, detail="Operación de otras manufactureras no encontrada")

    nucleo = NucleoEpistemicoContable()
    resultado = emitir_operacion_otras_manufactureras_contabilizada(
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

    return ContabilizarOtrasManufacturerasOut(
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
