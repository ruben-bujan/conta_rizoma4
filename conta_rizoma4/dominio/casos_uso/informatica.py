# -*- coding: utf-8 -*-
"""
Casos de uso de Informática — Dominio de servicios TI y desarrollo software.
=============================================================================

Casos de uso para contabilizar operaciones del dominio informático (servicios
informáticos, gastos de software) aplicando arquetipos sectoriales de
informática (ARC-INF-*) sobre cuentas PGC existentes.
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
from ..iae.arquetipos_informatica import (
    ARQUETIPOS_INFORMATICA,
    obtener_arquetipo_informatica,
)
from ..servicios.nucleo import NucleoEpistemicoContable


class ErrorInformatica(ErrorDominio):
    """Error específico del dominio de informática."""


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


def _aplicar_arquetipo_informatica_a_lineas(
    arquetipo,
    datos_operacion: dict[str, Decimal],
) -> AsientoPropuesto:
    """Aplica un arquetipo de informática generando líneas de asiento."""
    from ..casos_uso.obra import _aplicar_arquetipo_a_lineas as _aplicar
    return _aplicar(arquetipo, datos_operacion)


@dataclass(frozen=True)
class ResultadoOperacionInformatica:
    operacion_id: str
    hecho_id: str
    asiento_propuesto: AsientoPropuesto


def emitir_operacion_informatica_contabilizada(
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
) -> ResultadoOperacionInformatica:
    """
    Contabiliza una operación del dominio de informática aplicando el arquetipo
    sectorial indicado (ARC-INF-SERVICIO, ARC-INF-GASTO).

    Genera el asiento contable propuesto sobre cuentas PGC existentes,
    registra el hecho económico y la representación contable propuesta en el
    núcleo rizomático.
    """
    if not nucleo:
        raise ErrorInformatica("Núcleo contable es obligatorio")

    arquetipo = obtener_arquetipo_informatica(arquetipo_id)
    if arquetipo is None:
        raise ErrorInformatica(f"Arquetipo de informática no encontrado: {arquetipo_id}")

    datos_operacion = {
        "importe_base": importe_base,
        "tipo_iva": tipo_iva,
    }
    asiento = _aplicar_arquetipo_informatica_a_lineas(arquetipo, datos_operacion)
    if not asiento.cuadra:
        raise ErrorInformatica(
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
        hecho_id=f"HE-INF-{operacion_id}",
        entidad_id=operacion_id,
        tipo=f"OPERACION_INFORMATICA_{arquetipo_id}",
        descripcion=(
            f"Operación informática {operacion_id} ({arquetipo_id}): "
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
            "dominio": "informatica",
        },
    )
    nucleo.registrar_hecho(hecho, actor_id)

    autorizacion_id = f"AUT-INF-{operacion_id}"
    nucleo.autorizaciones[autorizacion_id] = Autorizacion(
        autorizacion_id=autorizacion_id,
        actor_id=actor_id,
        competencia=f"INFORMATICA_{arquetipo_id}",
        alcance="PROPUESTA",
        otorgada_en=datetime.now(),
    )

    representacion = RepresentacionContable(
        representacion_id=f"REP-INF-{operacion_id}",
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

    return ResultadoOperacionInformatica(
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
