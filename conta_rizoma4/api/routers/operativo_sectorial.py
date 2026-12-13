# -*- coding: utf-8 -*-
"""Endpoints de operativo sectorial genérico — todos los subdominios IAE.
=========================================================================

Expone unidades operativas, operaciones y líneas de operación para cualquier
sector económico (0 ganadería, 1 energía/agua, 2 industria química/minerales,
3 industria metales/mecánica, 4 otras manufactureras, 5 construcción, 6
comercio, 7 transporte, 8 finanzas/seguros/servicios, 9 otros servicios).

El endpoint de contabilización aplica cualquier arquetipo sectorial registrado
(ARC-*) y genera el asiento contable propuesto sobre cuentas PGC existentes.
"""
from __future__ import annotations

from datetime import date
from decimal import Decimal
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel

from ...custodia.modelo import (
    LineaOperacionSectorial, OperacionSectorial, UnidadOperativaSectorial,
)
from ...custodia.repositorios import (
    RepositorioLineaOperacionSectorial, RepositorioOperacionSectorial,
    RepositorioUnidadOperativaSectorial,
)
from ...dominio.casos_uso.operativo_sectorial import (
    contabilizar_operacion_sectorial, registrar_alta_unidad_operativa,
    registrar_operacion_sectorial,
)
from ...dominio.servicios.nucleo import NucleoEpistemicoContable
from .auth import requerir_usuario, requerir_roles


router = APIRouter(prefix="/operativo-sectorial", tags=["operativo-sectorial"])


# =============================================================================
# Modelos
# =============================================================================


class UnidadOperativaSectorialIn(BaseModel):
    unidad_id: str
    nombre: str
    subdominio_iae_codigo: str
    direccion: str | None = None
    municipio: str | None = None
    codigo_postal: str | None = None
    activo: bool = True


class LineaOperacionSectorialIn(BaseModel):
    linea_id: str
    operacion_id: str
    concepto: str
    cantidad_centimos: int = 0
    precio_unitario_centimos: int = 0
    tipo_iva_centimos: int = 2100


class OperacionSectorialIn(BaseModel):
    operacion_id: str
    unidad_id: str
    tipo_operacion: str  # venta | compra | servicio | gasto | cobro | pago | etc.
    tercero_id: str | None = None
    fecha: date | None = None
    importe_base_centimos: int = 0
    tipo_iva_centimos: int = 2100
    estado: str = "BORRADOR"
    observaciones: str | None = None


class ContabilizarOperacionIn(BaseModel):
    arquetipo_id: str  # ARC-CON-*, ARC-COM-*, ARC-TRA-* o cualquier arquetipo


class LineaOut(BaseModel):
    cuenta: str
    debe: int = 0
    haber: int = 0


class ContabilizarOperacionOut(BaseModel):
    operacion_id: str
    unidad_id: str
    tipo_operacion: str
    fecha: date
    importe_base_centimos: int
    tipo_iva_centimos: int
    importe_total_centimos: int
    estado: str
    hecho_id: str
    asiento: dict


# =============================================================================
# Unidades operativas sectoriales
# =============================================================================


@router.post("/unidades", status_code=201)
def crear_unidad(
    entrada: UnidadOperativaSectorialIn,
    usuario: dict = Depends(requerir_roles("admin")),
):
    unidad = UnidadOperativaSectorial(**entrada.model_dump())
    return RepositorioUnidadOperativaSectorial().crear(unidad)


@router.get("/unidades")
def listar_unidades(
    subdominio_iae_codigo: str | None = None,
    activo: bool | None = None,
    usuario: dict = Depends(requerir_usuario),
):
    return RepositorioUnidadOperativaSectorial().listar(
        subdominio_iae_codigo=subdominio_iae_codigo, activo=activo
    )


@router.get("/unidades/{unidad_id}")
def obtener_unidad(
    unidad_id: str,
    usuario: dict = Depends(requerir_usuario),
):
    d = RepositorioUnidadOperativaSectorial().obtener(unidad_id)
    if d is None:
        raise HTTPException(status_code=404, detail="Unidad operativa no encontrada")
    return d


# =============================================================================
# Operaciones sectoriales
# =============================================================================


@router.post("/operaciones", status_code=201)
def crear_operacion(
    entrada: OperacionSectorialIn,
    usuario: dict = Depends(requerir_roles("admin")),
):
    operacion = OperacionSectorial(**entrada.model_dump())
    actor_id = usuario.get("usuario_id")
    if actor_id:
        nucleo = NucleoEpistemicoContable()
        registrar_operacion_sectorial(nucleo, operacion, actor_id)
    return RepositorioOperacionSectorial().crear(operacion)


@router.get("/operaciones")
def listar_operaciones(
    unidad_id: str | None = None,
    estado: str | None = None,
    usuario: dict = Depends(requerir_usuario),
):
    return RepositorioOperacionSectorial().listar(
        unidad_id=unidad_id, estado=estado
    )


@router.get("/operaciones/{operacion_id}")
def obtener_operacion(
    operacion_id: str,
    usuario: dict = Depends(requerir_usuario),
):
    d = RepositorioOperacionSectorial().obtener(operacion_id)
    if d is None:
        raise HTTPException(status_code=404, detail="Operación sectorial no encontrada")
    return d


@router.post("/operaciones/{operacion_id}/contabilizar", status_code=201)
def contabilizar(
    operacion_id: str,
    entrada: ContabilizarOperacionIn,
    usuario: dict = Depends(requerir_roles("admin")),
):
    """
    Contabiliza la operación sectorial aplicando el arquetipo sectorial
    indicado (cualquier sector: ARC-CON-*, ARC-COM-*, ARC-TRA-* u otro).

    Devuelve el asiento contable propuesto (líneas sobre cuentas PGC existentes,
    importe total debe = haber) listo para visado/aprobación.
    """
    actor_id = usuario.get("usuario_id")
    if not actor_id:
        raise HTTPException(
            status_code=403, detail="Usuario sin identificador en el token"
        )

    operacion_d = RepositorioOperacionSectorial().obtener(operacion_id)
    if operacion_d is None:
        raise HTTPException(status_code=404, detail="Operación sectorial no encontrada")

    operacion = OperacionSectorial(
        operacion_id=operacion_d["operacion_id"],
        unidad_id=operacion_d["unidad_id"],
        tipo_operacion=operacion_d["tipo_operacion"],
        tercero_id=operacion_d.get("tercero_id"),
        fecha=operacion_d["fecha"],
        importe_base_centimos=operacion_d["importe_base_centimos"],
        tipo_iva_centimos=operacion_d["tipo_iva_centimos"],
        estado=operacion_d["estado"],
        observaciones=operacion_d.get("observaciones"),
    )

    nucleo = NucleoEpistemicoContable()
    resultado = contabilizar_operacion_sectorial(
        nucleo=nucleo,
        operacion=operacion,
        actor_id=actor_id,
        arquetipo_id=entrada.arquetipo_id,
    )

    # Actualizar estado a CONTABILIZADA
    operacion_actualizada = OperacionSectorial(
        operacion_id=resultado.operacion.operacion_id,
        unidad_id=resultado.operacion.unidad_id,
        tipo_operacion=resultado.operacion.tipo_operacion,
        tercero_id=resultado.operacion.tercero_id,
        fecha=resultado.operacion.fecha,
        importe_base_centimos=resultado.operacion.importe_base_centimos,
        tipo_iva_centimos=resultado.operacion.tipo_iva_centimos,
        estado="CONTABILIZADA",
        observaciones=resultado.operacion.observaciones,
    )
    RepositorioOperacionSectorial().crear(operacion_actualizada)

    return ContabilizarOperacionOut(
        operacion_id=resultado.operacion.operacion_id,
        unidad_id=resultado.operacion.unidad_id,
        tipo_operacion=resultado.operacion.tipo_operacion,
        fecha=resultado.operacion.fecha,
        importe_base_centimos=resultado.operacion.importe_base_centimos,
        tipo_iva_centimos=resultado.operacion.tipo_iva_centimos,
        importe_total_centimos=resultado.operacion.importe_base_centimos + resultado.operacion.tipo_iva_centimos,
        estado=resultado.operacion.estado,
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


# =============================================================================
# Líneas de operación sectorial
# =============================================================================


@router.post("/lineas", status_code=201)
def crear_linea(
    entrada: LineaOperacionSectorialIn,
    usuario: dict = Depends(requerir_roles("admin")),
):
    linea = LineaOperacionSectorial(**entrada.model_dump())
    return RepositorioLineaOperacionSectorial().crear(linea)


@router.get("/operaciones/{operacion_id}/lineas")
def listar_lineas(
    operacion_id: str,
    usuario: dict = Depends(requerir_usuario),
):
    return RepositorioLineaOperacionSectorial().listar_por_operacion(operacion_id)
