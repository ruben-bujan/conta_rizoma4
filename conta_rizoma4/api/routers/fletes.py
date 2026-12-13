# -*- coding: utf-8 -*-
"""Endpoints de fletes de transporte con contabilización (IAE División 7)."""
from __future__ import annotations

from datetime import date
from decimal import Decimal
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel

from ...custodia.modelo import Flete as FleteCustodia
from ...custodia.repositorios import RepositorioFlete
from ...dominio.casos_uso.transporte import emitir_flete_contabilizado
from ...dominio.entidades.transporte import Flete as FleteDominio
from ...dominio.servicios.nucleo import NucleoEpistemicoContable
from .auth import requerir_usuario, requerir_roles


router = APIRouter(prefix="/fletes", tags=["fletes"])


class FleteIn(BaseModel):
    flete_id: str
    vehiculo_id: str
    conductor_id: str
    ruta_id: str
    cliente_id: str
    fecha_servicio: date
    importe_base_centimos: int
    tipo_iva_centimos: int = 2100
    estado: str = "BORRADOR"
    observaciones: str | None = None


class CertificarFleteIn(BaseModel):
    fecha_servicio: date
    tipo_iva: str = "21"


class LineaOut(BaseModel):
    cuenta: str
    debe: int = 0
    haber: int = 0


class CertificarFleteOut(BaseModel):
    flete_id: str
    vehiculo_id: str
    conductor_id: str
    ruta_id: str
    cliente_id: str
    fecha_servicio: date
    importe_base_centimos: int
    tipo_iva_centimos: int
    importe_total_centimos: int
    estado: str
    hecho_id: str
    asiento: dict


@router.post("", status_code=201)
def crear(
    entrada: FleteIn,
    usuario: dict = Depends(requerir_roles("admin")),
):
    flete = Flete(**entrada.model_dump())
    return RepositorioFlete().crear(flete)


@router.get("")
def listar(
    estado: str | None = None,
    usuario: dict = Depends(requerir_usuario),
):
    return RepositorioFlete().listar(estado=estado)


@router.get("/{flete_id}")
def obtener(
    flete_id: str,
    usuario: dict = Depends(requerir_usuario),
):
    d = RepositorioFlete().obtener(flete_id)
    if d is None:
        raise HTTPException(status_code=404, detail="Flete no encontrado")
    return d


@router.post("/{flete_id}/certificar", status_code=201)
def certificar(
    flete_id: str,
    entrada: CertificarFleteIn,
    usuario: dict = Depends(requerir_roles("admin")),
):
    """
    Contabiliza el flete como servicio de transporte
    (arquetipo ARC-TRA-SERVICIO: 430 debe / 700 haber + 4721 haber).
    """
    actor_id = usuario.get("usuario_id")
    if not actor_id:
        raise HTTPException(
            status_code=403, detail="Usuario sin identificador en el token"
        )

    flete_d = RepositorioFlete().obtener(flete_id)
    if flete_d is None:
        raise HTTPException(status_code=404, detail="Flete no encontrado")

    try:
        tipo_iva = Decimal(entrada.tipo_iva)
    except Exception:
        raise HTTPException(status_code=400, detail="Tipo IVA inválido")
    if tipo_iva < 0:
        raise HTTPException(status_code=400, detail="El tipo IVA no puede ser negativo")

    flete = FleteDominio(
        flete_id=flete_d["flete_id"],
        vehiculo_id=flete_d["vehiculo_id"],
        conductor_id=flete_d["conductor_id"],
        ruta_id=flete_d["ruta_id"],
        cliente_id=flete_d["cliente_id"],
        fecha_servicio=flete_d["fecha_servicio"],
        importe_base=Decimal(flete_d["importe_base"]) / Decimal(100),
        tipo_iva=Decimal(flete_d["tipo_iva"]) / Decimal(100),
        estado=flete_d["estado"],
        observaciones=flete_d.get("observaciones"),
    )

    nucleo = NucleoEpistemicoContable()
    resultado = emitir_flete_contabilizado(
        nucleo=nucleo,
        flete=flete,
        actor_id=actor_id,
    )

    flete_persistido = FleteCustodia(
        flete_id=resultado.flete.flete_id,
        vehiculo_id=resultado.flete.vehiculo_id,
        conductor_id=resultado.flete.conductor_id,
        ruta_id=resultado.flete.ruta_id,
        cliente_id=resultado.flete.cliente_id,
        fecha_servicio=resultado.flete.fecha_servicio,
        importe_base_centimos=int(resultado.flete.importe_base * 100),
        tipo_iva_centimos=int(resultado.flete.tipo_iva * 100),
        estado="FACTURADO",
        observaciones=resultado.flete.observaciones,
    )
    RepositorioFlete().crear(flete_persistido)

    return CertificarFleteOut(
        flete_id=resultado.flete.flete_id,
        vehiculo_id=resultado.flete.vehiculo_id,
        conductor_id=resultado.flete.conductor_id,
        ruta_id=resultado.flete.ruta_id,
        cliente_id=resultado.flete.cliente_id,
        fecha_servicio=resultado.flete.fecha_servicio,
        importe_base_centimos=int(resultado.flete.importe_base * 100),
        tipo_iva_centimos=int(resultado.flete.tipo_iva * 100),
        importe_total_centimos=int(resultado.flete.importe_total * 100),
        estado=resultado.flete.estado,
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
