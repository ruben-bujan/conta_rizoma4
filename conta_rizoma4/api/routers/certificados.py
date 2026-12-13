# -*- coding: utf-8 -*-
"""Endpoints de certificados de avance de obra (INCIVSA, IAE División 5)."""
from __future__ import annotations

from datetime import date
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel

from ...custodia.modelo import Certificado
from ...custodia.repositorios import RepositorioCertificado
from .auth import requerir_usuario, requerir_roles


router = APIRouter(prefix="/certificados", tags=["certificados"])


class CertificadoIn(BaseModel):
    certificado_id: str
    obra_id: str
    numero_certificado: str
    fecha_emision: date
    importe_base_centimos: int
    tipo_iva_centimos: int
    fecha_vencimiento: date | None = None
    estado: str = "BORRADOR"
    usa_cuenta_436: bool = False
    motivo_no_facturacion: str | None = None
    notas: str | None = None


@router.post("", status_code=201)
def crear(
    entrada: CertificadoIn,
    usuario: dict = Depends(requerir_roles("admin")),
):
    certificado = Certificado(**entrada.model_dump())
    return RepositorioCertificado().crear(certificado)


@router.get("")
def listar_por_obra(
    obra_id: str,
    usuario: dict = Depends(requerir_usuario),
):
    return RepositorioCertificado().listar_por_obra(obra_id)


@router.get("/{certificado_id}")
def obtener(
    certificado_id: str,
    usuario: dict = Depends(requerir_usuario),
):
    d = RepositorioCertificado().obtener(certificado_id)
    if d is None:
        raise HTTPException(status_code=404, detail="Certificado no encontrado")
    return d
