# -*- coding: utf-8 -*-
"""
Endpoints de Construcción (IAE División 5).
===========================================

Exposes los arquetipos sectoriales de construcción y permite generar asientos
contables propuestos aplicando esos arquetipos sobre cuentas PGC existentes.

No modifica los routers existentes ni el núcleo. Es una capa de particularización
sectorial sobre la infraestructura vigente.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import Optional

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from ...dominio.iae.arquetipos_construccion import (
    ARQUETIPOS_CONSTRUCCION,
    ArquetipoSectorial,
    obtener_arquetipo_construccion,
    listar_arquetipos_construccion,
)
from ...dominio.iae.estructura_iae import (
    DOMINIOS_IAE,
    SUBDOMINIOS_IAE,
    obtener_dominio,
    obtener_subdominio,
    listar_subdominios_por_dominio,
)
from ...dominio.casos_uso.obra import (
    _aplicar_arquetipo_a_lineas,
    AsientoPropuesto,
)

router = APIRouter(prefix="/construccion", tags=["construccion"])


# =============================================================================
# Modelos de request/response
# =============================================================================


class ArquetipoOut(BaseModel):
    arquetipo_id: str
    subdominio_codigo: str
    codigo_iae_grupo: Optional[str]
    codigo_iae_epigrafe: Optional[str]
    nombre: str
    descripcion: str
    cuentas_debe: list[str]
    cuentas_haber: list[str]
    campos_requeridos: list[str]
    requiere_documentacion: bool
    cuenta_especial_nota: Optional[str]


class AsientoAplicarRequest(BaseModel):
    arquetipo_id: str
    importe_base: str  # String para evitar pérdida de precisión
    tipo_iva: str = "21"
    retencion_irpf: str = "0"
    fecha_operacion: Optional[date] = None


class LineaOut(BaseModel):
    cuenta: str
    debe: int = 0
    haber: int = 0


class AsientoAplicarResponse(BaseModel):
    arquetipo_id: str
    nombre_arquetipo: str
    lineas: list[LineaOut]
    cuadra: bool
    importe_total_debe: int
    importe_total_haber: int
    requiere_revision_humana: bool
    documento_requerido: Optional[str]


class DominioOut(BaseModel):
    codigo: str
    nombre: str
    descripcion: str


class SubdominioOut(BaseModel):
    codigo: str
    dominio_codigo: str
    nombre: str
    descripcion: str


# =============================================================================
# Endpoints
# =============================================================================


@router.get("/arquetipos", response_model=list[ArquetipoOut])
def listar_arquetipos() -> list[ArquetipoOut]:
    """Lista todos los arquetipos sectoriales de construcción disponibles."""
    resultado = []
    for arq in listar_arquetipos_construccion():
        resultado.append(
            ArquetipoOut(
                arquetipo_id=arq.arquetipo_id,
                subdominio_codigo=arq.subdominio_codigo,
                codigo_iae_grupo=arq.codigo_iae_grupo,
                codigo_iae_epigrafe=arq.codigo_iae_epigrafe,
                nombre=arq.nombre,
                descripcion=arq.descripcion,
                cuentas_debe=list(arq.cuentas_debe),
                cuentas_haber=list(arq.cuentas_haber),
                campos_requeridos=list(arq.campos_requeridos),
                requiere_documentacion=arq.requiere_documentacion,
                cuenta_especial_nota=arq.cuenta_especial_nota,
            )
        )
    return resultado


@router.get("/arquetipos/{arquetipo_id}", response_model=ArquetipoOut)
def obtener_arquetipo(arquetipo_id: str) -> ArquetipoOut:
    """Obtiene un arquetipo de construcción por su ID."""
    arq = obtener_arquetipo_construccion(arquetipo_id)
    if arq is None:
        raise HTTPException(
            status_code=404, detail=f"Arquetipo no encontrado: {arquetipo_id}"
        )
    return ArquetipoOut(
        arquetipo_id=arq.arquetipo_id,
        subdominio_codigo=arq.subdominio_codigo,
        codigo_iae_grupo=arq.codigo_iae_grupo,
        codigo_iae_epigrafe=arq.codigo_iae_epigrafe,
        nombre=arq.nombre,
        descripcion=arq.descripcion,
        cuentas_debe=list(arq.cuentas_debe),
        cuentas_haber=list(arq.cuentas_haber),
        campos_requeridos=list(arq.campos_requeridos),
        requiere_documentacion=arq.requiere_documentacion,
        cuenta_especial_nota=arq.cuenta_especial_nota,
    )


@router.post("/aplicar-arquetipo", response_model=AsientoAplicarResponse)
def aplicar_arquetipo(request: AsientoAplicarRequest) -> AsientoAplicarResponse:
    """
    Aplica un arquetipo de construcción a unos importes y genera el asiento
    contable propuesto sobre cuentas PGC existentes.

    El asiento queda como propuesta; requiere visado y aprobación según la
    matriz de competencias antes de registrarse en el mayor.
    """
    arquetipo = obtener_arquetipo_construccion(request.arquetipo_id)
    if arquetipo is None:
        raise HTTPException(
            status_code=404,
            detail=f"Arquetipo no encontrado: {request.arquetipo_id}",
        )

    try:
        importe_base = Decimal(request.importe_base)
        tipo_iva = Decimal(request.tipo_iva)
        retencion_irpf = Decimal(request.retencion_irpf)
    except Exception:
        raise HTTPException(
            status_code=400, detail="Importe base, tipo IVA o retención IRPF inválidos"
        )

    if importe_base < 0 or tipo_iva < 0 or retencion_irpf < 0:
        raise HTTPException(
            status_code=400, detail="Los importes no pueden ser negativos"
        )

    datos_operacion = {
        "importe_base": importe_base,
        "tipo_iva": tipo_iva,
        "retencion_irpf": retencion_irpf,
    }

    asiento = _aplicar_arquetipo_a_lineas(arquetipo, datos_operacion)

    return AsientoAplicarResponse(
        arquetipo_id=asiento.arquetipo_id,
        nombre_arquetipo=asiento.nombre_arquetipo,
        lineas=[
            LineaOut(cuenta=l.cuenta, debe=l.debe, haber=l.haber)
            for l in asiento.lineas
        ],
        cuadra=asiento.cuadra,
        importe_total_debe=asiento.importe_total_debe,
        importe_total_haber=asiento.importe_total_haber,
        requiere_revision_humana=asiento.requiere_revision_humana,
        documento_requerido=asiento.documento_requerido,
    )


@router.get("/dominios", response_model=list[DominioOut])
def listar_dominios() -> list[DominioOut]:
    """Lista los dominios IAE (secciones)."""
    return [
        DominioOut(codigo=d.codigo, nombre=d.nombre, descripcion=d.descripcion)
        for d in DOMINIOS_IAE.values()
    ]


@router.get("/subdominios", response_model=list[SubdominioOut])
def listar_subdominios(dominio_codigo: Optional[str] = None) -> list[SubdominioOut]:
    """Lista los subdominios IAE (divisiones), opcionalmente filtrados por dominio."""
    if dominio_codigo is not None:
        subdominios = listar_subdominios_por_dominio(dominio_codigo)
    else:
        subdominios = tuple(SUBDOMINIOS_IAE.values())
    return [
        SubdominioOut(
            codigo=s.codigo,
            dominio_codigo=s.dominio_codigo,
            nombre=s.nombre,
            descripcion=s.descripcion,
        )
        for s in subdominios
    ]
