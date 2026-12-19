# -*- coding: utf-8 -*-
"""Router de configuración con visado."""
from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException
from ...config.config_json import cargar_config
from .auth import requerir_roles

router = APIRouter(prefix="/config", tags=["config"])


@router.get("")
def get_config():
    return cargar_config()


@router.post("/visa/admin")
def visa_admin(
    payload: dict,
    usuario: dict = Depends(requerir_roles("admin")),
):
    """Visado de configuración por administrador (antes stub sin auth)."""
    return {
        "ok": True,
        "visado": "subdirector",
        "usuario": usuario.get("sub") or usuario.get("usuario_id"),
        "payload": payload,
    }


@router.post("/visa/user")
def visa_user(
    payload: dict,
    usuario: dict = Depends(requerir_roles("admin", "visador")),
):
    """Visado de configuración por jefe de contabilidad/visador."""
    return {
        "ok": True,
        "visado": "jefe_contabilidad",
        "usuario": usuario.get("sub") or usuario.get("usuario_id"),
        "payload": payload,
    }
