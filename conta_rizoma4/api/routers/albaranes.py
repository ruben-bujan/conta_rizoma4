# -*- coding: utf-8 -*-
"""Endpoints de albaranes de comercio con contabilización (IAE División 6)."""
from __future__ import annotations

from datetime import date
from decimal import Decimal
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel

from ...custodia.modelo import Albaran as AlbaranCustodia, Pedido as PedidoCustodia
from ...custodia.repositorios import (
    RepositorioAlbaran, RepositorioPedido,
)
from ...dominio.casos_uso.comercio import emitir_albaran_contabilizado
from ...dominio.entidades.comercio import Albaran as AlbaranDominio
from ...dominio.servicios.nucleo import NucleoEpistemicoContable
from .auth import requerir_usuario, requerir_roles


router = APIRouter(prefix="/albaranes", tags=["albaranes"])


class AlbaranIn(BaseModel):
    albaran_id: str
    pedido_id: str
    establecimiento_id: str
    cliente_id: str
    fecha_emision: date
    importe_base_centimos: int
    tipo_iva_centimos: int
    estado: str = "BORRADOR"
    observaciones: str | None = None


class CertificarAlbaranIn(BaseModel):
    fecha_emision: date
    tipo_iva: str = "21"


class LineaOut(BaseModel):
    cuenta: str
    debe: int = 0
    haber: int = 0


class CertificarAlbaranOut(BaseModel):
    albaran_id: str
    establecimiento_id: str
    cliente_id: str
    fecha_emision: date
    importe_base_centimos: int
    tipo_iva_centimos: int
    importe_total_centimos: int
    estado: str
    hecho_id: str
    asiento: dict


@router.post("", status_code=201)
def crear(
    entrada: AlbaranIn,
    usuario: dict = Depends(requerir_roles("admin")),
):
    albaran = Albaran(**entrada.model_dump())
    return RepositorioAlbaran().crear(albaran)


@router.get("")
def listar(
    pedido_id: str | None = None,
    usuario: dict = Depends(requerir_usuario),
):
    if pedido_id:
        return RepositorioAlbaran().listar_por_pedido(pedido_id)
    return RepositorioAlbaran().listar()


@router.get("/{albaran_id}")
def obtener(
    albaran_id: str,
    usuario: dict = Depends(requerir_usuario),
):
    d = RepositorioAlbaran().obtener(albaran_id)
    if d is None:
        raise HTTPException(status_code=404, detail="Albarán no encontrado")
    return d


@router.post("/{albaran_id}/certificar", status_code=201)
def certificar(
    albaran_id: str,
    entrada: CertificarAlbaranIn,
    usuario: dict = Depends(requerir_roles("admin")),
):
    """
    Contabiliza el albarán como venta de mercaderías (arquetipo ARC-COM-VENTA:
    430 debe / 700 haber + 4721 haber) y genera el asiento propuesto.
    """
    actor_id = usuario.get("usuario_id")
    if not actor_id:
        raise HTTPException(
            status_code=403, detail="Usuario sin identificador en el token"
        )

    albaran_d = RepositorioAlbaran().obtener(albaran_id)
    if albaran_d is None:
        raise HTTPException(status_code=404, detail="Albarán no encontrado")

    try:
        tipo_iva = Decimal(entrada.tipo_iva)
    except Exception:
        raise HTTPException(status_code=400, detail="Tipo IVA inválido")
    if tipo_iva < 0:
        raise HTTPException(status_code=400, detail="El tipo IVA no puede ser negativo")

    albaran = AlbaranDominio(
        albaran_id=albaran_d["albaran_id"],
        pedido_id=albaran_d["pedido_id"],
        establecimiento_id=albaran_d["establecimiento_id"],
        cliente_id=albaran_d["cliente_id"],
        fecha_emision=albaran_d["fecha_emision"],
        importe_base=Decimal(albaran_d["importe_base"]) / Decimal(100),
        tipo_iva=Decimal(albaran_d["tipo_iva"]) / Decimal(100),
        estado=albaran_d["estado"],
        observaciones=albaran_d.get("observaciones"),
    )

    nucleo = NucleoEpistemicoContable()
    resultado = emitir_albaran_contabilizado(
        nucleo=nucleo,
        albaran=albaran,
        actor_id=actor_id,
    )

    # Persistir el albarán (ya existe, se actualiza estado a ENTREGADO)
    albaran_persistido = AlbaranCustodia(
        albaran_id=resultado.albaran.albaran_id,
        pedido_id=resultado.albaran.pedido_id,
        establecimiento_id=resultado.albaran.establecimiento_id,
        cliente_id=resultado.albaran.cliente_id,
        fecha_emision=resultado.albaran.fecha_emision,
        importe_base_centimos=int(resultado.albaran.importe_base * 100),
        tipo_iva_centimos=int(resultado.albaran.tipo_iva * 100),
        estado="ENTREGADO",
        observaciones=resultado.albaran.observaciones,
    )
    RepositorioAlbaran().crear(albaran_persistido)

    return CertificarAlbaranOut(
        albaran_id=resultado.albaran.albaran_id,
        establecimiento_id=resultado.albaran.establecimiento_id,
        cliente_id=resultado.albaran.cliente_id,
        fecha_emision=resultado.albaran.fecha_emision,
        importe_base_centimos=int(resultado.albaran.importe_base * 100),
        tipo_iva_centimos=int(resultado.albaran.tipo_iva * 100),
        importe_total_centimos=int(resultado.albaran.importe_total * 100),
        estado=resultado.albaran.estado,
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
