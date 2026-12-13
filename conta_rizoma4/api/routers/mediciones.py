# -*- coding: utf-8 -*-
"""Endpoints de mediciones de avance de obra (INCIVSA, IAE División 5)."""
from __future__ import annotations

from datetime import date
from decimal import Decimal
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel

from ...custodia.modelo import Medicion, Certificado, PartidaPresupuesto
from ...custodia.repositorios import (
    RepositorioMedicion, RepositorioPartida, RepositorioCertificado,
)
from ...dominio.servicios.nucleo import NucleoEpistemicoContable
from ...dominio.casos_uso.obra import certificar_medicion
from .auth import requerir_usuario, requerir_roles


router = APIRouter(prefix="/mediciones", tags=["mediciones"])


class MedicionIn(BaseModel):
    medicion_id: str
    obra_id: str
    partida_id: str
    cantidad_medida_centimos: int
    fecha_medicion: date
    estado: str = "BORRADOR"
    observaciones: str | None = None


class CertificarMedicionIn(BaseModel):
    numero_certificado: str
    fecha_emision: date
    tipo_iva: str = "21"
    usa_cuenta_436: bool = False


class LineaOut(BaseModel):
    cuenta: str
    debe: int = 0
    haber: int = 0


class CertificarMedicionOut(BaseModel):
    certificado_id: str
    obra_id: str
    numero_certificado: str
    fecha_emision: date
    importe_base_centimos: int
    tipo_iva_centimos: int
    importe_total_centimos: int
    estado: str
    usa_cuenta_436: bool
    hecho_id: str
    asiento: dict


@router.post("", status_code=201)
def crear(
    entrada: MedicionIn,
    usuario: dict = Depends(requerir_roles("admin")),
):
    medicion = Medicion(**entrada.model_dump())
    return RepositorioMedicion().crear(medicion)


@router.get("")
def listar_por_obra(
    obra_id: str,
    usuario: dict = Depends(requerir_usuario),
):
    return RepositorioMedicion().listar_por_obra(obra_id)


@router.get("/{medicion_id}")
def obtener(
    medicion_id: str,
    usuario: dict = Depends(requerir_usuario),
):
    d = RepositorioMedicion().obtener(medicion_id)
    if d is None:
        raise HTTPException(status_code=404, detail="Medición no encontrada")
    return d


@router.post("/{medicion_id}/certificar", status_code=201)
def certificar(
    medicion_id: str,
    entrada: CertificarMedicionIn,
    usuario: dict = Depends(requerir_roles("admin")),
):
    """
    Cierra el flujo partida → medición → certificado → asiento contable.

    Lee la medición y su partida de presupuesto, calcula el importe base,
    crea el certificado, lo contabiliza (arquetipo de construcción) y lo
    persiste. Devuelve el certificado, el hecho económico y el asiento
    propuesto (líneas contables sobre cuentas PGC existentes).
    """
    actor_id = usuario.get("usuario_id")
    if not actor_id:
        raise HTTPException(
            status_code=403, detail="Usuario sin identificador en el token"
        )

    medicion_d = RepositorioMedicion().obtener(medicion_id)
    if medicion_d is None:
        raise HTTPException(status_code=404, detail="Medición no encontrada")

    partida_d = RepositorioPartida().obtener(medicion_d["partida_id"])
    if partida_d is None:
        raise HTTPException(
            status_code=404, detail="Partida de presupuesto no encontrada"
        )

    try:
        tipo_iva = Decimal(entrada.tipo_iva)
    except Exception:
        raise HTTPException(status_code=400, detail="Tipo IVA inválido")
    if tipo_iva < 0:
        raise HTTPException(status_code=400, detail="El tipo IVA no puede ser negativo")

    medicion = Medicion(
        medicion_id=medicion_d["medicion_id"],
        obra_id=medicion_d["obra_id"],
        partida_id=medicion_d["partida_id"],
        cantidad_medida_centimos=medicion_d["cantidad_medida"],
        fecha_medicion=medicion_d["fecha_medicion"],
        estado=medicion_d["estado"],
        observaciones=medicion_d.get("observaciones"),
    )
    partida = PartidaPresupuesto(
        partida_id=partida_d["partida_id"],
        obra_id=partida_d["obra_id"],
        codigo_capitulo=partida_d["codigo_capitulo"],
        descripcion=partida_d["descripcion"],
        unidad_medida=partida_d["unidad_medida"],
        cantidad_presupuestada_centimos=partida_d["cantidad_presupuestada"],
        precio_unitario_presupuesto_centimos=partida_d["precio_unitario_presupuesto"],
        cantidad_ejecutada_centimos=partida_d["cantidad_ejecutada"],
        estado=partida_d["estado"],
    )

    nucleo = NucleoEpistemicoContable()
    resultado = certificar_medicion(
        nucleo=nucleo,
        medicion=medicion,
        partida=partida,
        actor_id=actor_id,
        numero_certificado=entrada.numero_certificado,
        fecha_emision=entrada.fecha_emision,
        tipo_iva=tipo_iva,
        usa_cuenta_436=entrada.usa_cuenta_436,
    )

    # Persistir el certificado generado
    certificado_persistido = Certificado(
        certificado_id=resultado.certificado.certificado_id,
        obra_id=resultado.certificado.obra_id,
        numero_certificado=resultado.certificado.numero_certificado,
        fecha_emision=resultado.certificado.fecha_emision,
        importe_base_centimos=int(resultado.certificado.importe_base * 100),
        tipo_iva_centimos=int(resultado.certificado.tipo_iva * 100),
        fecha_vencimiento=resultado.certificado.fecha_vencimiento,
        estado=resultado.certificado.estado,
        usa_cuenta_436=resultado.certificado.usa_cuenta_436,
        motivo_no_facturacion=resultado.certificado.motivo_no_facturacion,
        notas=resultado.certificado.notas,
    )
    RepositorioCertificado().crear(certificado_persistido)

    return CertificarMedicionOut(
        certificado_id=resultado.certificado.certificado_id,
        obra_id=resultado.certificado.obra_id,
        numero_certificado=resultado.certificado.numero_certificado,
        fecha_emision=resultado.certificado.fecha_emision,
        importe_base_centimos=int(resultado.certificado.importe_base * 100),
        tipo_iva_centimos=int(resultado.certificado.tipo_iva * 100),
        importe_total_centimos=int(resultado.certificado.importe_total * 100),
        estado=resultado.certificado.estado,
        usa_cuenta_436=resultado.certificado.usa_cuenta_436,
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
