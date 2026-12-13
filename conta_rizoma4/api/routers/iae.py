# -*- coding: utf-8 -*-
"""
Endpoints unificados de IAE — Dominios económicos sectoriales.
=============================================================

Exposes todos los arquetipos sectoriales registrados (Construcción, Comercio,
Transporte y futuros) bajo el prefijo /iae. Permite listar arquetipos por
subdominio y aplicar cualquier arquetipo para generar asientos contables
propuestos sobre cuentas PGC existentes.

No modifica los routers existentes ni el núcleo.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import Optional

from fastapi import APIRouter, HTTPException, Query
from pydantic import BaseModel

from ...dominio.iae.estructura_iae import (
    DOMINIOS_IAE,
    SUBDOMINIOS_IAE,
    obtener_dominio,
    obtener_subdominio,
    listar_subdominios_por_dominio,
)
from ...dominio.iae.arquetipos_construccion import (
    listar_arquetipos_construccion,
    obtener_arquetipo_construccion as obtener_con,
)
from ...dominio.iae.arquetipos_comercio import (
    listar_arquetipos_comercio,
    obtener_arquetipo_comercio as obtener_com,
)
from ...dominio.iae.arquetipos_transporte import (
    listar_arquetipos_transporte,
    obtener_arquetipo_transporte as obtener_tra,
)
from ...dominio.iae.arquetipos_ciencia import (
    listar_arquetipos_ciencia,
    obtener_arquetipo_ciencia as obtener_cie,
)
from ...dominio.iae.arquetipos_clinico import (
    listar_arquetipos_clinico,
    obtener_arquetipo_clinico as obtener_cli,
)
from ...dominio.iae.arquetipos_fiabilidad import (
    listar_arquetipos_fiabilidad,
    obtener_arquetipo_fiabilidad as obtener_fia,
)
from ...dominio.iae.arquetipos_informatica import (
    listar_arquetipos_informatica,
    obtener_arquetipo_informatica as obtener_inf,
)
from ...dominio.iae.arquetipos_juridico import (
    listar_arquetipos_juridico,
    obtener_arquetipo_juridico as obtener_jur,
)
from ...dominio.iae.arquetipos_ganaderia import (
    listar_arquetipos_ganaderia,
    obtener_arquetipo_ganaderia as obtener_gan,
)
from ...dominio.iae.arquetipos_energia import (
    listar_arquetipos_energia,
    obtener_arquetipo_energia as obtener_ene,
)
from ...dominio.iae.arquetipos_industria_quimica import (
    listar_arquetipos_industria_quimica,
    obtener_arquetipo_industria_quimica as obtener_iqui,
)
from ...dominio.iae.arquetipos_industria_metales import (
    listar_arquetipos_industria_metales,
    obtener_arquetipo_industria_metales as obtener_imeta,
)
from ...dominio.iae.arquetipos_otras_manufactureras import (
    listar_arquetipos_otras_manufactureras,
    obtener_arquetipo_otras_manufactureras as obtener_otras,
)
from ...dominio.iae.arquetipos_finanzas import (
    listar_arquetipos_finanzas,
    obtener_arquetipo_finanzas as obtener_fin,
)
from ...dominio.iae.arquetipos_otros_servicios import (
    listar_arquetipos_otros_servicios,
    obtener_arquetipo_otros_servicios as obtener_otros,
)
from ...dominio.casos_uso.obra import _aplicar_arquetipo_a_lineas, AsientoPropuesto

router = APIRouter(prefix="/iae", tags=["iae"])


# =============================================================================
# Modelos de request/response
# =============================================================================


class ArquetipoOut(BaseModel):
    arquetipo_id: str
    subdominio_codigo: str
    nombre_subdominio: str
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
    importe_base: str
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
    num_arquetipos: int


# =============================================================================
# Registro unificado de arquetipos por subdominio
# =============================================================================

_ARQUETIPOS_POR_SUBDOMINIO: dict[str, tuple] = {
    "0": tuple(listar_arquetipos_ganaderia()),
    "1": tuple(listar_arquetipos_energia()),
    "2": tuple(listar_arquetipos_industria_quimica()),
    "3": tuple(listar_arquetipos_industria_metales()),
    "4": tuple(listar_arquetipos_otras_manufactureras()),
    "5": tuple(listar_arquetipos_construccion()),
    "6": tuple(listar_arquetipos_comercio()),
    "7": tuple(listar_arquetipos_transporte()),
    "8": tuple(listar_arquetipos_finanzas()),
    "9": tuple(listar_arquetipos_otros_servicios()),
    "C": tuple(listar_arquetipos_ciencia()),
    "L": tuple(listar_arquetipos_clinico()),
    "F": tuple(listar_arquetipos_fiabilidad()),
    "I": tuple(listar_arquetipos_informatica()),
    "J": tuple(listar_arquetipos_juridico()),
}

_OBTENER_POR_SUBDOMINIO: dict[str, callable] = {
    "0": obtener_gan,
    "1": obtener_ene,
    "2": obtener_iqui,
    "3": obtener_imeta,
    "4": obtener_otras,
    "5": obtener_con,
    "6": obtener_com,
    "7": obtener_tra,
    "8": obtener_fin,
    "9": obtener_otros,
    "C": obtener_cie,
    "L": obtener_cli,
    "F": obtener_fia,
    "I": obtener_inf,
    "J": obtener_jur,
}


def _arquetipo_a_out(arq, subdominio_nombre: str) -> ArquetipoOut:
    return ArquetipoOut(
        arquetipo_id=arq.arquetipo_id,
        subdominio_codigo=arq.subdominio_codigo,
        nombre_subdominio=subdominio_nombre,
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


# =============================================================================
# Endpoints
# =============================================================================


@router.get("/arquetipos", response_model=list[ArquetipoOut])
def listar_todos_los_arquetipos(
    subdominio: Optional[str] = Query(
        None, description="Filtrar por código de subdominio (ej. 5, 6, 7)"
    ),
) -> list[ArquetipoOut]:
    """Lista arquetipos sectoriales, opcionalmente filtrados por subdominio."""
    if subdominio is not None:
        if subdominio not in _ARQUETIPOS_POR_SUBDOMINIO:
            raise HTTPException(
                status_code=404,
                detail=f"No hay arquetipos registrados para el subdominio {subdominio}",
            )
        sub = obtener_subdominio(subdominio)
        if sub is None:
            raise HTTPException(
                status_code=404, detail=f"Subdominio no encontrado: {subdominio}"
            )
        arqs = _ARQUETIPOS_POR_SUBDOMINIO[subdominio]
        return [_arquetipo_a_out(a, sub.nombre) for a in arqs]

    resultado = []
    for sub_codigo, arqs in _ARQUETIPOS_POR_SUBDOMINIO.items():
        sub = obtener_subdominio(sub_codigo)
        for a in arqs:
            resultado.append(_arquetipo_a_out(a, sub.nombre if sub else sub_codigo))
    return resultado


@router.get("/arquetipos/{arquetipo_id}", response_model=ArquetipoOut)
def obtener_arquetipo(arquetipo_id: str) -> ArquetipoOut:
    """Obtiene un arquetipo sectorial por su ID, en cualquier subdominio."""
    for sub_codigo, obtener_fn in _OBTENER_POR_SUBDOMINIO.items():
        arq = obtener_fn(arquetipo_id)
        if arq is not None:
            sub = obtener_subdominio(sub_codigo)
            return _arquetipo_a_out(arq, sub.nombre if sub else sub_codigo)
    raise HTTPException(
        status_code=404, detail=f"Arquetipo no encontrado: {arquetipo_id}"
    )


@router.post("/aplicar-arquetipo", response_model=AsientoAplicarResponse)
def aplicar_arquetipo(request: AsientoAplicarRequest) -> AsientoAplicarResponse:
    """
    Aplica un arquetipo sectorial a unos importes y genera el asiento
    contable propuesto sobre cuentas PGC existentes.

    El asiento queda como propuesta; requiere visado y aprobación según la
    matriz de competencias antes de registrarse en el mayor.
    """
    arquetipo = None
    for obtener_fn in _OBTENER_POR_SUBDOMINIO.values():
        arquetipo = obtener_fn(request.arquetipo_id)
        if arquetipo is not None:
            break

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

    asiento: AsientoPropuesto = _aplicar_arquetipo_a_lineas(arquetipo, datos_operacion)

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

    resultado = []
    for s in subdominios:
        num_arqs = len(_ARQUETIPOS_POR_SUBDOMINIO.get(s.codigo, ()))
        resultado.append(
            SubdominioOut(
                codigo=s.codigo,
                dominio_codigo=s.dominio_codigo,
                nombre=s.nombre,
                descripcion=s.descripcion,
                num_arquetipos=num_arqs,
            )
        )
    return resultado
