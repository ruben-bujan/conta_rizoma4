# -*- coding: utf-8 -*-
"""
Casos de uso de Industrias transformadoras de metales / mecánica de precisión
— IAE División 3.
==============================================================================

Casos de uso para contabilizar operaciones del dominio de industrias de metales
(venta de productos metálicos, compras de materias primas) aplicando arquetipos
sectoriales de industrias de metales (ARC-IND-METALES-*) sobre cuentas PGC
existentes.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date, datetime
from decimal import Decimal, ROUND_HALF_UP
from typing import Optional

from ..entidades.contables import (
    Actor,
    Autorizacion,
    EstadoRepresentacion,
    Linea,
    RepresentacionContable,
    Rol,
)
from ..entidades.economicas import (
    EntidadContable,
    FechaEconomica,
    HechoEconomico,
    EstadoEpistemologico,
    Magnitud,
)
from ..excepciones import ErrorDominio
from ..iae.arquetipos_industria_metales import (
    ARQUETIPOS_INDUSTRIA_METALES,
    obtener_arquetipo_industria_metales,
)
from ..servicios.nucleo import NucleoEpistemicoContable


class ErrorIndustriaMetales(ErrorDominio):
    """Error específico del dominio de industrias de metales."""


def _centimos(valor: Decimal | int | float | None) -> int:
    if valor is None:
        return 0
    d = Decimal(str(valor))
    return int(d.quantize(Decimal("1"), rounding=ROUND_HALF_UP))


@dataclass(frozen=True)
class AsientoPropuesto:
    arquetipo_id: str
    nombre_arquetipo: str
    lineas: tuple[Linea, ...]
    cuadra: bool
    importe_total_debe: int
    importe_total_haber: int
    requiere_revision_humana: bool = True
    documento_requerido: Optional[str] = None


def _aplicar_arquetipo_industria_metales_a_lineas(
    arquetipo,
    datos_operacion: dict[str, Decimal],
) -> AsientoPropuesto:
    """Aplica un arquetipo de industrias de metales generando líneas de asiento."""
    from ..casos_uso.obra import _aplicar_arquetipo_a_lineas as _aplicar
    return _aplicar(arquetipo, datos_operacion)


@dataclass(frozen=True)
class ResultadoOperacionIndustriaMetales:
    operacion_id: str
    hecho_id: str
    asiento_propuesto: AsientoPropuesto


def emitir_operacion_industria_metales_contabilizada(
    nucleo: NucleoEpistemicoContable,
    operacion_id: str,
    nombre: str,
    actor_id: str,
    arquetipo_id: str,
    importe_base: Decimal,
    tipo_iva: Decimal = Decimal("21"),
    fecha: Optional[date] = None,
    tercero_id: Optional[str] = None,
    observaciones: Optional[str] = None,
) -> ResultadoOperacionIndustriaMetales:
    """
    Contabiliza una operación del dominio de industrias de metales aplicando
    el arquetipo sectorial indicado (ARC-IND-METALES-VENTA,
    ARC-IND-METALES-COMPRA, ARC-IND-METALES-COBRACLIENTE,
    ARC-IND-METALES-PAGOPROVEEDOR).
    """
    if not nucleo:
        raise ErrorIndustriaMetales("Núcleo contable es obligatorio")

    arquetipo = obtener_arquetipo_industria_metales(arquetipo_id)
    if arquetipo is None:
        raise ErrorIndustriaMetales(
            f"Arquetipo de industrias de metales no encontrado: {arquetipo_id}"
        )

    datos_operacion = {
        "importe_base": importe_base,
        "tipo_iva": tipo_iva,
    }
    asiento = _aplicar_arquetipo_industria_metales_a_lineas(arquetipo, datos_operacion)
    if not asiento.cuadra:
        raise ErrorIndustriaMetales(
            f"El asiento del arquetipo {arquetipo.arquetipo_id} no cuadra: "
            f"debe={asiento.importe_total_debe}, haber={asiento.importe_total_haber}"
        )

    nucleo.registrar_actor(
        Actor(actor_id=actor_id, nombre=actor_id, tipo="HUMANO", rol=Rol.OPERARIO),
        ahora=datetime.now(),
    )
    nucleo.registrar_entidad(
        EntidadContable(
            entidad_id=operacion_id,
            nombre=nombre,
            moneda="EUR",
        ),
        actor_id=actor_id,
        ahora=datetime.now(),
    )

    fecha_op = fecha or date.today()
    importe_total_centimos = int((importe_base * Decimal("100")).quantize(Decimal("1")))
    iva_centimos = int(((importe_base * tipo_iva / Decimal("100")) * Decimal("100")).quantize(Decimal("1")))
    hecho = HechoEconomico(
        hecho_id=f"HE-IND-METALES-{operacion_id}",
        entidad_id=operacion_id,
        tipo=f"OPERACION_INDUSTRIA_METALES_{arquetipo_id}",
        descripcion=(
            f"Operación de industrias de metales {operacion_id} ({arquetipo_id}): "
            f"{importe_total_centimos + iva_centimos} EUR"
        ),
        ocurrido=FechaEconomica(tipo="EXACTA", inicio=datetime.combine(fecha_op, datetime.min.time())),
        conocido_en=datetime.now(),
        registrado_en=datetime.now(),
        estado_economico="CONTABILIZADA",
        estado_epistemologico=EstadoEpistemologico.DECLARADO,
        partes=(),
        magnitudes=(
            Magnitud(tipo="importe_base", importe=importe_total_centimos, moneda="EUR"),
            Magnitud(tipo="importe_iva", importe=iva_centimos, moneda="EUR"),
        ),
        relaciones={
            "operacion_id": operacion_id,
            "arquetipo_aplicado": arquetipo.arquetipo_id,
            "dominio": "industria_metales",
        },
    )
    nucleo.registrar_hecho(hecho, actor_id)

    autorizacion_id = f"AUT-IND-METALES-{operacion_id}"
    nucleo.autorizaciones[autorizacion_id] = Autorizacion(
        autorizacion_id=autorizacion_id,
        actor_id=actor_id,
        competencia=f"INDUSTRIA_METALES_{arquetipo_id}",
        alcance="PROPUESTA",
        otorgada_en=datetime.now(),
    )

    representacion = RepresentacionContable(
        representacion_id=f"REP-IND-METALES-{operacion_id}",
        hecho_ids=(hecho.hecho_id,),
        interpretacion_id="",
        decision_id="",
        criterio_ids=(),
        marco="PGC_ESPAÑOL",
        fecha_contable=datetime.combine(fecha_op, datetime.min.time()),
        lineas=asiento.lineas,
        autorizacion_id=autorizacion_id,
        estado=EstadoRepresentacion.PROPUESTA,
    )

    return ResultadoOperacionIndustriaMetales(
        operacion_id=operacion_id,
        hecho_id=hecho.hecho_id,
        asiento_propuesto=AsientoPropuesto(
            arquetipo_id=asiento.arquetipo_id,
            nombre_arquetipo=asiento.nombre_arquetipo,
            lineas=asiento.lineas,
            cuadra=asiento.cuadra,
            importe_total_debe=asiento.importe_total_debe,
            importe_total_haber=asiento.importe_total_haber,
            requiere_revision_humana=asiento.requiere_revision_humana,
            documento_requerido=asiento.documento_requerido,
        ),
    )
