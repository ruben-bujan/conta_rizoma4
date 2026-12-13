# -*- coding: utf-8 -*-
"""
Casos de uso de Transporte — Dominio IAE División 7.
====================================================

Casos de uso para alta de vehículo, conductor, ruta y flete con
contabilización, apoyados en el núcleo rizomático existente y los arquetipos
sectoriales de transporte (ARC-TRA-*) sobre cuentas PGC existentes.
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
from ..entidades.transporte import (
    Conductor,
    EstadoFlete,
    EstadoVehiculo,
    Flete,
    HechoEconomicoTransporte,
    Ruta,
    Vehiculo,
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
from ..iae.arquetipos_transporte import (
    ARQUETIPOS_TRANSPORTE,
    obtener_arquetipo_transporte,
)
from ..servicios.nucleo import NucleoEpistemicoContable


class ErrorTransporte(ErrorDominio):
    """Error específico del dominio de transporte."""


def _centimos(valor: Decimal | int | float | None) -> int:
    if valor is None:
        return 0
    d = Decimal(str(valor))
    return int(d.quantize(Decimal("1"), rounding=ROUND_HALF_UP))


# =============================================================================
# Caso de uso: Alta de vehículo
# =============================================================================


@dataclass(frozen=True)
class ResultadoAltaVehiculo:
    vehiculo: Vehiculo
    hecho_id: str


def registrar_alta_vehiculo(
    nucleo: NucleoEpistemicoContable,
    vehiculo: Vehiculo,
    actor_id: str,
) -> ResultadoAltaVehiculo:
    if not nucleo:
        raise ErrorTransporte("Núcleo contable es obligatorio")

    nucleo.registrar_actor(
        Actor(actor_id=actor_id, nombre=actor_id, tipo="HUMANO", rol=Rol.OPERARIO),
        ahora=datetime.now(),
    )
    nucleo.registrar_entidad(
        EntidadContable(
            entidad_id=vehiculo.vehiculo_id,
            nombre=f"Vehículo {vehiculo.matricula}",
            moneda="EUR",
        ),
        actor_id=actor_id,
        ahora=datetime.now(),
    )

    hecho = HechoEconomico(
        hecho_id=f"HE-VEH-{vehiculo.vehiculo_id}",
        entidad_id=vehiculo.vehiculo_id,
        tipo="VEHICULO_ALTA",
        descripcion=f"Alta de vehículo: {vehiculo.matricula} ({vehiculo.marca or ''} {vehiculo.modelo or ''})",
        ocurrido=FechaEconomica(tipo="EXACTA", inicio=datetime.combine(date.today(), datetime.min.time())),
        conocido_en=datetime.now(),
        registrado_en=datetime.now(),
        estado_economico=vehiculo.activo and "ACTIVO" or "BAJA",
        estado_epistemologico=EstadoEpistemologico.DECLARADO,
        partes=(),
        magnitudes=(),
        relaciones={
            "vehiculo_id": vehiculo.vehiculo_id,
            "matricula": vehiculo.matricula,
            "subdominio_iae": vehiculo.subdominio_iae_codigo,
        },
    )
    nucleo.registrar_hecho(hecho, actor_id)

    return ResultadoAltaVehiculo(vehiculo=vehiculo, hecho_id=hecho.hecho_id)


# =============================================================================
# Caso de uso: Alta de conductor
# =============================================================================


@dataclass(frozen=True)
class ResultadoAltaConductor:
    conductor: Conductor
    hecho_id: str


def registrar_alta_conductor(
    nucleo: NucleoEpistemicoContable,
    conductor: Conductor,
    actor_id: str,
) -> ResultadoAltaConductor:
    if not nucleo:
        raise ErrorTransporte("Núcleo contable es obligatorio")

    nucleo.registrar_actor(
        Actor(actor_id=actor_id, nombre=actor_id, tipo="HUMANO", rol=Rol.OPERARIO),
        ahora=datetime.now(),
    )
    nucleo.registrar_entidad(
        EntidadContable(
            entidad_id=conductor.conductor_id,
            nombre=conductor.nombre,
            moneda="EUR",
        ),
        actor_id=actor_id,
        ahora=datetime.now(),
    )

    hecho = HechoEconomico(
        hecho_id=f"HE-COND-{conductor.conductor_id}",
        entidad_id=conductor.conductor_id,
        tipo="CONDUCTOR_ALTA",
        descripcion=f"Alta de conductor: {conductor.nombre} ({conductor.nif or ''})",
        ocurrido=FechaEconomica(tipo="EXACTA", inicio=datetime.combine(date.today(), datetime.min.time())),
        conocido_en=datetime.now(),
        registrado_en=datetime.now(),
        estado_economico=conductor.activo and "ACTIVO" or "INACTIVO",
        estado_epistemologico=EstadoEpistemologico.DECLARADO,
        partes=(),
        magnitudes=(),
        relaciones={
            "conductor_id": conductor.conductor_id,
            "nif": conductor.nif or "",
            "licencia": conductor.licencia or "",
        },
    )
    nucleo.registrar_hecho(hecho, actor_id)

    return ResultadoAltaConductor(conductor=conductor, hecho_id=hecho.hecho_id)


# =============================================================================
# Caso de uso: Registro de flete con contabilización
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
class ResultadoFlete:
    flete: Flete
    hecho_id: str
    asiento_propuesto: AsientoPropuesto


def _aplicar_arquetipo_transporte_a_lineas(
    arquetipo,
    datos_operacion: dict[str, Decimal],
) -> AsientoPropuesto:
    """Aplica un arquetipo de transporte generando líneas de asiento."""
    from ..casos_uso.obra import _aplicar_arquetipo_a_lineas as _aplicar
    return _aplicar(arquetipo, datos_operacion)


def emitir_flete_contabilizado(
    nucleo: NucleoEpistemicoContable,
    flete: Flete,
    actor_id: str,
    arquetipo_id: str = "ARC-TRA-SERVICIO",
) -> ResultadoFlete:
    """
    Emite un flete de transporte y genera el asiento contable propuesto
    aplicando el arquetipo sectorial de transporte (por defecto
    ARC-TRA-SERVICIO: 430 debe / 700 haber + 4721 haber).
    """
    if not nucleo:
        raise ErrorTransporte("Núcleo contable es obligatorio")

    arquetipo = obtener_arquetipo_transporte(arquetipo_id)
    if arquetipo is None:
        raise ErrorTransporte(f"Arquetipo de transporte no encontrado: {arquetipo_id}")

    datos_operacion = {
        "importe_base": flete.importe_base,
        "tipo_iva": flete.tipo_iva,
    }
    asiento = _aplicar_arquetipo_transporte_a_lineas(arquetipo, datos_operacion)
    if not asiento.cuadra:
        raise ErrorTransporte(
            f"El asiento del arquetipo {arquetipo.arquetipo_id} no cuadra: "
            f"debe={asiento.importe_total_debe}, haber={asiento.importe_total_haber}"
        )

    nucleo.registrar_actor(
        Actor(actor_id=actor_id, nombre=actor_id, tipo="HUMANO", rol=Rol.OPERARIO),
        ahora=datetime.now(),
    )
    nucleo.registrar_entidad(
        EntidadContable(
            entidad_id=flete.flete_id,
            nombre=f"Flete {flete.flete_id}",
            moneda="EUR",
        ),
        actor_id=actor_id,
        ahora=datetime.now(),
    )

    hecho = HechoEconomico(
        hecho_id=f"HE-FLETE-{flete.flete_id}",
        entidad_id=flete.flete_id,
        tipo="FLETE_TRANSPORTE",
        descripcion=(
            f"Flete {flete.flete_id} de transporte: {flete.importe_total} EUR"
        ),
        ocurrido=FechaEconomica(tipo="EXACTA", inicio=datetime.combine(flete.fecha_servicio, datetime.min.time())),
        conocido_en=datetime.now(),
        registrado_en=datetime.now(),
        estado_economico=flete.estado,
        estado_epistemologico=EstadoEpistemologico.DECLARADO,
        partes=(),
        magnitudes=(
            Magnitud(tipo="importe_base", importe=_centimos(flete.importe_base), moneda="EUR"),
            Magnitud(tipo="importe_iva", importe=_centimos(flete.importe_iva), moneda="EUR"),
            Magnitud(tipo="importe_total", importe=_centimos(flete.importe_total), moneda="EUR"),
        ),
        relaciones={
            "flete_id": flete.flete_id,
            "vehiculo_id": flete.vehiculo_id,
            "conductor_id": flete.conductor_id,
            "ruta_id": flete.ruta_id,
            "cliente_id": flete.cliente_id,
            "arquetipo_aplicado": arquetipo.arquetipo_id,
        },
    )
    nucleo.registrar_hecho(hecho, actor_id)

    autorizacion_id = f"AUT-FLETE-{flete.flete_id}"
    nucleo.autorizaciones[autorizacion_id] = Autorizacion(
        autorizacion_id=autorizacion_id,
        actor_id=actor_id,
        competencia="FLETE_TRANSPORTE",
        alcance="PROPUESTA",
        otorgada_en=datetime.now(),
    )

    representacion = RepresentacionContable(
        representacion_id=f"REP-FLETE-{flete.flete_id}",
        hecho_ids=(hecho.hecho_id,),
        interpretacion_id="",
        decision_id="",
        criterio_ids=(),
        marco="PGC_ESPAÑOL",
        fecha_contable=datetime.combine(flete.fecha_servicio, datetime.min.time()),
        lineas=asiento.lineas,
        autorizacion_id=autorizacion_id,
        estado=EstadoRepresentacion.PROPUESTA,
    )

    return ResultadoFlete(
        flete=flete,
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
