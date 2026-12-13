# -*- coding: utf-8 -*-
"""Endpoints de subcontratas de obra (INCIVSA, IAE División 5)."""
from __future__ import annotations

from datetime import date
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel

from ...custodia.modelo import Subcontrata
from ...custodia.repositorios import RepositorioSubcontrata
from .auth import requerir_usuario, requerir_roles


router = APIRouter(prefix="/subcontratas", tags=["subcontratas"])


class SubcontrataIn(BaseModel):
    subcontrata_id: str
    empresa_id: str
    tercero_id: str
    especialidad: str
    fecha_contrato: date | None = None
    activo: bool = True


@router.post("", status_code=201)
def crear(
    entrada: SubcontrataIn,
    usuario: dict = Depends(requerir_roles("admin")),
):
    empresa_id = usuario.get("empresa_id")
    if not empresa_id:
        raise HTTPException(status_code=403, detail="Usuario sin empresa asociada en el token")
    entrada.empresa_id = empresa_id
    subcontrata = Subcontrata(**entrada.model_dump())
    return RepositorioSubcontrata().crear(subcontrata)


@router.get("")
def listar(
    usuario: dict = Depends(requerir_usuario),
):
    empresa_id = usuario.get("empresa_id")
    if not empresa_id:
        raise HTTPException(status_code=403, detail="Usuario sin empresa asociada en el token")
    return RepositorioSubcontrata().listar(empresa_id)


@router.get("/{subcontrata_id}")
def obtener(
    subcontrata_id: str,
    usuario: dict = Depends(requerir_usuario),
):
    empresa_id = usuario.get("empresa_id")
    if not empresa_id:
        raise HTTPException(status_code=403, detail="Usuario sin empresa asociada en el token")
    d = RepositorioSubcontrata().obtener(subcontrata_id)
    if d is None:
        raise HTTPException(status_code=404, detail="Subcontrata no encontrada")
    if d.get("empresa_id") != empresa_id:
        raise HTTPException(status_code=404, detail="Subcontrata no encontrada")
    return d
