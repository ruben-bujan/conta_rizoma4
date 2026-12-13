# -*- coding: utf-8 -*-
"""Endpoints de pedidos y líneas de pedido de comercio (IAE División 6)."""
from __future__ import annotations

from datetime import date
from decimal import Decimal
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel

from ...custodia.modelo import LineaPedido, Pedido
from ...custodia.repositorios import (
    RepositorioLineaPedido, RepositorioPedido,
)
from .auth import requerir_usuario, requerir_roles


router = APIRouter(prefix="/pedidos", tags=["pedidos"])


class LineaPedidoIn(BaseModel):
    linea_id: str
    pedido_id: str
    producto: str
    cantidad_centimos: int = 0
    precio_unitario_centimos: int = 0
    tipo_iva_centimos: int = 2100


class PedidoIn(BaseModel):
    pedido_id: str
    establecimiento_id: str
    tercero_id: str
    tipo: str  # "VENTA" | "COMPRA"
    fecha_pedido: date
    estado: str = "BORRADOR"
    observaciones: str | None = None


@router.post("", status_code=201)
def crear_pedido(
    entrada: PedidoIn,
    usuario: dict = Depends(requerir_roles("admin")),
):
    if entrada.tipo not in ("VENTA", "COMPRA"):
        raise HTTPException(status_code=400, detail="tipo debe ser VENTA o COMPRA")
    pedido = Pedido(**entrada.model_dump())
    return RepositorioPedido().crear(pedido)


@router.get("")
def listar_por_establecimiento(
    establecimiento_id: str,
    usuario: dict = Depends(requerir_usuario),
):
    return RepositorioPedido().listar_por_establecimiento(establecimiento_id)


@router.get("/{pedido_id}")
def obtener_pedido(
    pedido_id: str,
    usuario: dict = Depends(requerir_usuario),
):
    d = RepositorioPedido().obtener(pedido_id)
    if d is None:
        raise HTTPException(status_code=404, detail="Pedido no encontrado")
    return d


# ─── Líneas de pedido ───────────────────────────────────────────────────

class LineaPedidoRouter:
    pass


@router.post("/lineas", status_code=201, tags=["pedidos"])
def crear_linea_pedido(
    entrada: LineaPedidoIn,
    usuario: dict = Depends(requerir_roles("admin")),
):
    linea = LineaPedido(**entrada.model_dump())
    return RepositorioLineaPedido().crear(linea)


@router.get("/{pedido_id}/lineas", tags=["pedidos"])
def listar_lineas_pedido(
    pedido_id: str,
    usuario: dict = Depends(requerir_usuario),
):
    return RepositorioLineaPedido().listar_por_pedido(pedido_id)
