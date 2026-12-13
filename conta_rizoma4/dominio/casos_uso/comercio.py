# -*- coding: utf-8 -*-
"""
Casos de uso de Comercio — Dominio IAE División 6.
==================================================

Casos de uso para alta de establecimiento, pedido de venta y albarán con
contabilización, apoyados en el núcleo rizomático existente y los arquetipos
sectoriales de comercio (ARC-COM-*) sobre cuentas PGC existentes.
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
from ..entidades.comercio import (
    Albaran,
    EstadoAlbaran,
    EstadoPedido,
    HechoEconomicoComercio,
    LineaPedido,
    Pedido,
)
from ..entidades.economicas import (
    EntidadContable,
    FechaEconomica,
    HechoEconomico,
    EstadoEpistemologico,
    Magnitud,
    Tercero,
)
from ..excepciones import ErrorDominio
from ..iae.arquetipos_comercio import (
    ARQUETIPOS_COMERCIO,
    obtener_arquetipo_comercio,
)
from ..servicios.nucleo import NucleoEpistemicoContable


class ErrorComercio(ErrorDominio):
    """Error específico del dominio de comercio."""


def _centimos(valor: Decimal | int | float | None) -> int:
    if valor is None:
        return 0
    d = Decimal(str(valor))
    return int(d.quantize(Decimal("1"), rounding=ROUND_HALF_UP))


# =============================================================================
# Caso de uso: Alta de establecimiento
# =============================================================================


@dataclass(frozen=True)
class ResultadoAltaEstablecimiento:
    establecimiento: Establecimiento
    hecho_id: str


def registrar_alta_establecimiento(
    nucleo: NucleoEpistemicoContable,
    establecimiento: Establecimiento,
    actor_id: str,
) -> ResultadoAltaEstablecimiento:
    """Da de alta un establecimiento y registra su hecho en el núcleo."""
    if not nucleo:
        raise ErrorComercio("Núcleo contable es obligatorio")

    nucleo.registrar_actor(
        Actor(actor_id=actor_id, nombre=actor_id, tipo="HUMANO", rol=Rol.OPERARIO),
        ahora=datetime.now(),
    )
    nucleo.registrar_entidad(
        EntidadContable(
            entidad_id=establecimiento.establecimiento_id,
            nombre=establecimiento.nombre,
            moneda="EUR",
        ),
        actor_id=actor_id,
        ahora=datetime.now(),
    )

    hecho = HechoEconomico(
        hecho_id=f"HE-EST-{establecimiento.establecimiento_id}",
        entidad_id=establecimiento.establecimiento_id,
        tipo="ESTABLECIMIENTO_ALTA",
        descripcion=f"Alta de establecimiento: {establecimiento.nombre}",
        ocurrido=FechaEconomica(tipo="EXACTA", inicio=datetime.combine(date.today(), datetime.min.time())),
        conocido_en=datetime.now(),
        registrado_en=datetime.now(),
        estado_economico="ACTIVO",
        estado_epistemologico=EstadoEpistemologico.DECLARADO,
        partes=(),
        magnitudes=(),
        relaciones={
            "establecimiento_id": establecimiento.establecimiento_id,
            "subdominio_iae": establecimiento.subdominio_iae_codigo,
        },
    )
    nucleo.registrar_hecho(hecho, actor_id)

    return ResultadoAltaEstablecimiento(establecimiento=establecimiento, hecho_id=hecho.hecho_id)


# =============================================================================
# Caso de uso: Registro de pedido de venta/compra
# =============================================================================


@dataclass(frozen=True)
class ResultadoPedido:
    pedido: Pedido
    hecho_id: str


def registrar_pedido(
    nucleo: NucleoEpistemicoContable,
    pedido: Pedido,
    actor_id: str,
) -> ResultadoPedido:
    """Registra un pedido de venta o compra de mercaderías."""
    if not nucleo:
        raise ErrorComercio("Núcleo contable es obligatorio")

    nucleo.registrar_actor(
        Actor(actor_id=actor_id, nombre=actor_id, tipo="HUMANO", rol=Rol.OPERARIO),
        ahora=datetime.now(),
    )
    nucleo.registrar_entidad(
        EntidadContable(
            entidad_id=pedido.pedido_id,
            nombre=f"Pedido {pedido.pedido_id} ({pedido.tipo})",
            moneda="EUR",
        ),
        actor_id=actor_id,
        ahora=datetime.now(),
    )

    hecho = HechoEconomico(
        hecho_id=f"HE-PEDIDO-{pedido.pedido_id}",
        entidad_id=pedido.pedido_id,
        tipo="PEDIDO",
        descripcion=(
            f"Pedido de {pedido.tipo.lower()} {pedido.pedido_id} de "
            f"establecimiento {pedido.establecimiento_id}: {pedido.importe_total} EUR"
        ),
        ocurrido=FechaEconomica(tipo="EXACTA", inicio=datetime.combine(pedido.fecha_pedido, datetime.min.time())),
        conocido_en=datetime.now(),
        registrado_en=datetime.now(),
        estado_economico=pedido.estado,
        estado_epistemologico=EstadoEpistemologico.DECLARADO,
        partes=(),
        magnitudes=(
            Magnitud(tipo="importe_base", importe=_centimos(pedido.importe_base_total), moneda="EUR"),
            Magnitud(tipo="importe_iva", importe=_centimos(pedido.importe_iva_total), moneda="EUR"),
            Magnitud(tipo="importe_total", importe=_centimos(pedido.importe_total), moneda="EUR"),
        ),
        relaciones={
            "pedido_id": pedido.pedido_id,
            "establecimiento_id": pedido.establecimiento_id,
            "tercero_id": pedido.tercero_id,
            "tipo": pedido.tipo,
            "estado": pedido.estado,
        },
    )
    nucleo.registrar_hecho(hecho, actor_id)

    return ResultadoPedido(pedido=pedido, hecho_id=hecho.hecho_id)


# =============================================================================
# Caso de uso: Emisión de albarán con contabilización (venta)
# =============================================================================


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


@dataclass(frozen=True)
class ResultadoAlbaran:
    albaran: Albaran
    hecho_id: str
    asiento_propuesto: AsientoPropuesto


def _aplicar_arquetipo_comercio_a_lineas(
    arquetipo,
    datos_operacion: dict[str, Decimal],
) -> AsientoPropuesto:
    """Aplica un arquetipo de comercio generando líneas de asiento."""
    from ..casos_uso.obra import _aplicar_arquetipo_a_lineas as _aplicar
    return _aplicar(arquetipo, datos_operacion)


def emitir_albaran_contabilizado(
    nucleo: NucleoEpistemicoContable,
    albaran: Albaran,
    actor_id: str,
    arquetipo_id: str = "ARC-COM-VENTA",
) -> ResultadoAlbaran:
    """
    Emite un albarán de venta y genera el asiento contable propuesto
    aplicando el arquetipo sectorial de comercio (por defecto ARC-COM-VENTA:
    430 debe / 700 haber + 4721 haber).

    El importe base y el IVA se redondean a céntimos (regla C3).
    """
    if not nucleo:
        raise ErrorComercio("Núcleo contable es obligatorio")

    arquetipo = obtener_arquetipo_comercio(arquetipo_id)
    if arquetipo is None:
        raise ErrorComercio(f"Arquetipo de comercio no encontrado: {arquetipo_id}")

    datos_operacion = {
        "importe_base": albaran.importe_base,
        "tipo_iva": albaran.tipo_iva,
    }
    asiento = _aplicar_arquetipo_comercio_a_lineas(arquetipo, datos_operacion)
    if not asiento.cuadra:
        raise ErrorComercio(
            f"El asiento del arquetipo {arquetipo.arquetipo_id} no cuadra: "
            f"debe={asiento.importe_total_debe}, haber={asiento.importe_total_haber}"
        )

    nucleo.registrar_actor(
        Actor(actor_id=actor_id, nombre=actor_id, tipo="HUMANO", rol=Rol.OPERARIO),
        ahora=datetime.now(),
    )
    nucleo.registrar_entidad(
        EntidadContable(
            entidad_id=albaran.albaran_id,
            nombre=f"Albarán {albaran.albaran_id}",
            moneda="EUR",
        ),
        actor_id=actor_id,
        ahora=datetime.now(),
    )

    hecho = HechoEconomico(
        hecho_id=f"HE-ALBARAN-{albaran.albaran_id}",
        entidad_id=albaran.albaran_id,
        tipo="ALBARAN_VENTA",
        descripcion=(
            f"Albarán {albaran.albaran_id} de venta: {albaran.importe_total} EUR"
        ),
        ocurrido=FechaEconomica(tipo="EXACTA", inicio=datetime.combine(albaran.fecha_emision, datetime.min.time())),
        conocido_en=datetime.now(),
        registrado_en=datetime.now(),
        estado_economico="CONTRASTADO_PARCIALMENTE",
        estado_epistemologico=EstadoEpistemologico.DECLARADO,
        partes=(),
        magnitudes=(
            Magnitud(tipo="importe_base", importe=_centimos(albaran.importe_base), moneda="EUR"),
            Magnitud(tipo="importe_iva", importe=_centimos(albaran.importe_iva), moneda="EUR"),
            Magnitud(tipo="importe_total", importe=_centimos(albaran.importe_total), moneda="EUR"),
        ),
        relaciones={
            "albaran_id": albaran.albaran_id,
            "pedido_id": albaran.pedido_id,
            "establecimiento_id": albaran.establecimiento_id,
            "cliente_id": albaran.cliente_id,
            "arquetipo_aplicado": arquetipo.arquetipo_id,
        },
    )
    nucleo.registrar_hecho(hecho, actor_id)

    autorizacion_id = f"AUT-ALB-{albaran.albaran_id}"
    nucleo.autorizaciones[autorizacion_id] = Autorizacion(
        autorizacion_id=autorizacion_id,
        actor_id=actor_id,
        competencia="ALBARAN_VENTA",
        alcance="PROPUESTA",
        otorgada_en=datetime.now(),
    )

    representacion = RepresentacionContable(
        representacion_id=f"REP-ALB-{albaran.albaran_id}",
        hecho_ids=(hecho.hecho_id,),
        interpretacion_id="",
        decision_id="",
        criterio_ids=(),
        marco="PGC_ESPAÑOL",
        fecha_contable=datetime.combine(albaran.fecha_emision, datetime.min.time()),
        lineas=asiento.lineas,
        autorizacion_id=autorizacion_id,
        estado=EstadoRepresentacion.PROPUESTA,
    )

    return ResultadoAlbaran(
        albaran=albaran,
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
