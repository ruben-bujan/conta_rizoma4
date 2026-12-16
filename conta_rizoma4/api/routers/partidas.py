# -*- coding: utf-8 -*-
"""Endpoints de partidas de presupuesto de obra (INCIVSA, IAE División 5)."""
from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel

from ...custodia.modelo import PartidaPresupuesto
from ...custodia.repositorios import RepositorioPartida
from .auth import requerir_usuario, requerir_roles


router = APIRouter(prefix="/partidas", tags=["partidas"])


class PartidaIn(BaseModel):
    partida_id: str
    actividad_id: str
    codigo_capitulo: str
    descripcion: str
    unidad_medida: str
    cantidad_presupuestada_centimos: int = 0
    precio_unitario_presupuesto_centimos: int = 0
    cantidad_ejecutada_centimos: int = 0
    estado: str = "PRESUPUESTADO"


@router.post("", status_code=201)
def crear(
    entrada: PartidaIn,
    usuario: dict = Depends(requerir_roles("admin")),
):
    partida = PartidaPresupuesto(**entrada.model_dump())
    return RepositorioPartida().crear(partida)


@router.get("")
def listar_por_actividad(
    actividad_id: str,
    usuario: dict = Depends(requerir_usuario),
):
    return RepositorioPartida().listar_por_actividad(actividad_id)


@router.get("/{partida_id}")
def obtener(
    partida_id: str,
    usuario: dict = Depends(requerir_usuario),
):
    d = RepositorioPartida().obtener(partida_id)
    if d is None:
        raise HTTPException(status_code=404, detail="Partida no encontrada")
    return d
