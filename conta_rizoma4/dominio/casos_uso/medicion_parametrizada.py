# -*- coding: utf-8 -*-
"""
Casos de uso de Medición parametrizada — tipos de medición y fórmulas (SISIC 0404/0405).
=======================================================================================

Casos de uso para alta de tipos de medición con fórmulas y parámetros,
y registro de mediciones parametrizadas sobre unidades de obra.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date, datetime
from decimal import Decimal
from typing import Optional

from ..entidades.medicion_parametrizada import (
    TipoMedicion,
    MedicionParametrizada,
)
from ..entidades.contables import Actor, Rol
from ..entidades.economicas import (
    EntidadContable,
    FechaEconomica,
    HechoEconomico,
    EstadoEpistemologico,
    Magnitud,
)
from ..excepciones import ErrorDominio
from ..servicios.nucleo import NucleoEpistemicoContable


class ErrorMedicionParametrizada(ErrorDominio):
    """Error específico del dominio de medición parametrizada."""


@dataclass(frozen=True)
class ResultadoAltaTipoMedicion:
    tipo_medicion: TipoMedicion
    hecho_id: str


def alta_tipo_medicion(
    nucleo: NucleoEpistemicoContable,
    tipo_medicion: TipoMedicion,
    actor_id: str,
) -> ResultadoAltaTipoMedicion:
    """Da de alta un tipo de medición con fórmula y parámetros."""
    if not nucleo:
        raise ErrorMedicionParametrizada("Núcleo contable es obligatorio")
    ahora = datetime.now()
    try:
        nucleo.registrar_actor(
            Actor(actor_id=actor_id, nombre=actor_id, tipo="HUMANO", rol=Rol.OPERARIO),
            ahora=ahora,
        )
    except ErrorDominio:
        pass
    nucleo.registrar_entidad(
        EntidadContable(
            entidad_id=tipo_medicion.tipo_medicion_id,
            nombre=tipo_medicion.descripcion,
            moneda="EUR",
        ),
        actor_id=actor_id,
        ahora=ahora,
    )
    hecho = HechoEconomico(
        hecho_id=f"HE-MED-TIPO-{tipo_medicion.tipo_medicion_id}",
        entidad_id=tipo_medicion.tipo_medicion_id,
        tipo="MEDICION_TIPO_ALTA",
        descripcion=f"Alta de tipo de medición: {tipo_medicion.descripcion}",
        ocurrido=FechaEconomica(tipo="EXACTA", inicio=ahora),
        conocido_en=ahora,
        registrado_en=ahora,
        estado_economico="ACTIVO",
        estado_epistemologico=EstadoEpistemologico.DECLARADO,
        partes=(),
        magnitudes=(),
        relaciones={
            "tipo": "tipo_medicion",
            "tipo_n1": tipo_medicion.tipo_medicion_n1,
            "tipo_n2": tipo_medicion.tipo_medicion_n2,
            "formula": tipo_medicion.formula or "",
            "parametros": tipo_medicion.parametros or "",
        },
    )
    nucleo.registrar_hecho(hecho, actor_id)
    return ResultadoAltaTipoMedicion(tipo_medicion=tipo_medicion, hecho_id=hecho.hecho_id)


@dataclass(frozen=True)
class ResultadoRegistroMedicionParametrizada:
    medicion: MedicionParametrizada
    hecho_id: str


def registrar_medicion_parametrizada(
    nucleo: NucleoEpistemicoContable,
    medicion: MedicionParametrizada,
    actor_id: str,
) -> ResultadoRegistroMedicionParametrizada:
    """Registra una medición con valores de parámetros múltiples."""
    if not nucleo:
        raise ErrorMedicionParametrizada("Núcleo contable es obligatorio")
    ahora = datetime.now()
    try:
        nucleo.registrar_actor(
            Actor(actor_id=actor_id, nombre=actor_id, tipo="HUMANO", rol=Rol.OPERARIO),
            ahora=ahora,
        )
    except ErrorDominio:
        pass
    nucleo.registrar_entidad(
        EntidadContable(
            entidad_id=medicion.medicion_id,
            nombre=f"Medición {medicion.medicion_id}",
            moneda="EUR",
        ),
        actor_id=actor_id,
        ahora=ahora,
    )
    hecho = HechoEconomico(
        hecho_id=f"HE-MED-PARAM-{medicion.medicion_id}",
        entidad_id=medicion.medicion_id,
        tipo="MEDICION_PARAMETRIZADA",
        descripcion=(
            f"Medición parametrizada {medicion.medicion_id} de obra "
            f"{medicion.obra_id}, partida {medicion.partida_id}"
        ),
        ocurrido=FechaEconomica(
            tipo="EXACTA",
            inicio=datetime.combine(medicion.fecha_medicion, datetime.min.time()),
        ),
        conocido_en=ahora,
        registrado_en=ahora,
        estado_economico="EN_EJECUCION",
        estado_epistemologico=EstadoEpistemologico.DECLARADO,
        partes=(),
        magnitudes=(
            Magnitud(
                tipo="cantidad_base",
                importe=medicion.cantidad_base_centimos,
                moneda="EUR",
            ),
        ),
        relaciones={
            "obra_id": medicion.obra_id,
            "partida_id": medicion.partida_id,
            "tipo_medicion_id": medicion.tipo_medicion_id,
            "estado": medicion.estado,
        },
    )
    nucleo.registrar_hecho(hecho, actor_id)
    return ResultadoRegistroMedicionParametrizada(
        medicion=medicion,
        hecho_id=hecho.hecho_id,
    )
