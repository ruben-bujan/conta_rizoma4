# -*- coding: utf-8 -*-
"""Endpoints de vehículos, conductores y rutas de transporte (IAE División 7)."""
from __future__ import annotations

from datetime import date
from decimal import Decimal
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel

from ...custodia.modelo import Conductor, Ruta, Vehiculo
from ...custodia.repositorios import (
    RepositorioConductor, RepositorioRuta, RepositorioVehiculo,
)
from .auth import requerir_usuario, requerir_roles


# ─── Vehículos ──────────────────────────────────────────────────────────

router_vehiculos = APIRouter(prefix="/vehiculos", tags=["vehiculos"])


class VehiculoIn(BaseModel):
    vehiculo_id: str
    matricula: str
    marca: str | None = None
    modelo: str | None = None
    tipo: str | None = None
    activo: bool = True
    subdominio_iae_codigo: str = "7"


@router_vehiculos.post("", status_code=201)
def crear(
    entrada: VehiculoIn,
    usuario: dict = Depends(requerir_roles("admin")),
):
    v = Vehiculo(**entrada.model_dump())
    return RepositorioVehiculo().crear(v)


@router_vehiculos.get("")
def listar(
    activo: bool | None = None,
    usuario: dict = Depends(requerir_usuario),
):
    return RepositorioVehiculo().listar(activo=activo)


@router_vehiculos.get("/{vehiculo_id}")
def obtener(
    vehiculo_id: str,
    usuario: dict = Depends(requerir_usuario),
):
    d = RepositorioVehiculo().obtener(vehiculo_id)
    if d is None:
        raise HTTPException(status_code=404, detail="Vehículo no encontrado")
    return d


# ─── Conductores ────────────────────────────────────────────────────────

router_conductores = APIRouter(prefix="/conductores", tags=["conductores"])


class ConductorIn(BaseModel):
    conductor_id: str
    nombre: str
    nif: str | None = None
    licencia: str | None = None
    activo: bool = True


@router_conductores.post("", status_code=201)
def crear(
    entrada: ConductorIn,
    usuario: dict = Depends(requerir_roles("admin")),
):
    c = Conductor(**entrada.model_dump())
    return RepositorioConductor().crear(c)


@router_conductores.get("")
def listar(
    activo: bool | None = None,
    usuario: dict = Depends(requerir_usuario),
):
    return RepositorioConductor().listar(activo=activo)


@router_conductores.get("/{conductor_id}")
def obtener(
    conductor_id: str,
    usuario: dict = Depends(requerir_usuario),
):
    d = RepositorioConductor().obtener(conductor_id)
    if d is None:
        raise HTTPException(status_code=404, detail="Conductor no encontrado")
    return d


# ─── Rutas ──────────────────────────────────────────────────────────────

router_rutas = APIRouter(prefix="/rutas", tags=["rutas"])


class RutaIn(BaseModel):
    ruta_id: str
    origen: str
    destino: str
    distancia_km_centimos: int = 0
    activo: bool = True


@router_rutas.post("", status_code=201)
def crear(
    entrada: RutaIn,
    usuario: dict = Depends(requerir_roles("admin")),
):
    r = Ruta(**entrada.model_dump())
    return RepositorioRuta().crear(r)


@router_rutas.get("")
def listar(
    activo: bool | None = None,
    usuario: dict = Depends(requerir_usuario),
):
    return RepositorioRuta().listar(activo=activo)


@router_rutas.get("/{ruta_id}")
def obtener(
    ruta_id: str,
    usuario: dict = Depends(requerir_usuario),
):
    d = RepositorioRuta().obtener(ruta_id)
    if d is None:
        raise HTTPException(status_code=404, detail="Ruta no encontrada")
    return d
