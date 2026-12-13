# -*- coding: utf-8 -*-
"""Endpoints de establecimientos de comercio (IAE División 6)."""
from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel

from ...custodia.modelo import Establecimiento
from ...custodia.repositorios import RepositorioEstablecimiento
from .auth import requerir_usuario, requerir_roles


router = APIRouter(prefix="/establecimientos", tags=["establecimientos"])


class EstablecimientoIn(BaseModel):
    establecimiento_id: str
    nombre: str
    direccion: str | None = None
    municipio: str | None = None
    codigo_postal: str | None = None
    activo: bool = True
    subdominio_iae_codigo: str = "6"


@router.post("", status_code=201)
def crear(
    entrada: EstablecimientoIn,
    usuario: dict = Depends(requerir_roles("admin")),
):
    est = Establecimiento(**entrada.model_dump())
    return RepositorioEstablecimiento().crear(est)


@router.get("")
def listar(
    activo: bool | None = None,
    usuario: dict = Depends(requerir_usuario),
):
    return RepositorioEstablecimiento().listar(activo=activo)


@router.get("/{establecimiento_id}")
def obtener(
    establecimiento_id: str,
    usuario: dict = Depends(requerir_usuario),
):
    d = RepositorioEstablecimiento().obtener(establecimiento_id)
    if d is None:
        raise HTTPException(status_code=404, detail="Establecimiento no encontrado")
    return d
