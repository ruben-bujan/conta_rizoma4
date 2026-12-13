# -*- coding: utf-8 -*-
"""
Casos de uso de operativo sectorial genérico — todos los subdominios IAE.
=========================================================================

Caso de uso único y parametrizado que da servicio a cualquier sector económico
(0 ganadería, 1 energía/agua, 2 industria química/minerales, 3 industria
metales/mecánica, 4 otras manufactureras, 5 construcción, 6 comercio, 7
transporte, 8 finanzas/seguros/servicios, 9 otros servicios).

Aplica cualquier arquetipo sectorial registrado (ARC-*) sobre cuentas PGC
existentes, registra el hecho económico en el núcleo rizomático y genera la
representación contable propuesta.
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
    Tercero,
)
from ..entidades.operativo_sectorial import (
    OperacionSectorial,
    UnidadOperativaSectorial,
    EstadoOperacionSectorial,
)
from ..excepciones import ErrorDominio
from ..iae.arquetipos_comercio import obtener_arquetipo_comercio
from ..iae.arquetipos_construccion import obtener_arquetipo_construccion
from ..iae.arquetipos_ciencia import obtener_arquetipo_ciencia
from ..iae.arquetipos_clinico import obtener_arquetipo_clinico
from ..iae.arquetipos_fiabilidad import obtener_arquetipo_fiabilidad
from ..iae.arquetipos_informatica import obtener_arquetipo_informatica
from ..iae.arquetipos_juridico import obtener_arquetipo_juridico
from ..iae.arquetipos_ganaderia import obtener_arquetipo_ganaderia
from ..iae.arquetipos_energia import obtener_arquetipo_energia
from ..iae.arquetipos_industria_quimica import obtener_arquetipo_industria_quimica
from ..iae.arquetipos_industria_metales import obtener_arquetipo_industria_metales
from ..iae.arquetipos_otras_manufactureras import obtener_arquetipo_otras_manufactureras
from ..iae.arquetipos_finanzas import obtener_arquetipo_finanzas
from ..iae.arquetipos_otros_servicios import obtener_arquetipo_otros_servicios
from ..iae.arquetipos_transporte import obtener_arquetipo_transporte
from ..servicios.nucleo import NucleoEpistemicoContable


class ErrorOperativoSectorial(ErrorDominio):
    """Error específico del operativo sectorial genérico."""


def _centimos(valor: Decimal | int | float | None) -> int:
    if valor is None:
        return 0
    d = Decimal(str(valor))
    return int(d.quantize(Decimal("1"), rounding=ROUND_HALF_UP))


# Mapeo de prefijo de arquetipo → función obtenedora por sector.
_OBTENEDORES_ARQUETIPO: dict[str, callable] = {
    "ARC-CON": obtener_arquetipo_construccion,
    "ARC-COM": obtener_arquetipo_comercio,
    "ARC-TRA": obtener_arquetipo_transporte,
    "ARC-CIE": obtener_arquetipo_ciencia,
    "ARC-CLI": obtener_arquetipo_clinico,
    "ARC-FIA": obtener_arquetipo_fiabilidad,
    "ARC-INF": obtener_arquetipo_informatica,
    "ARC-JUR": obtener_arquetipo_juridico,
    "ARC-GAN": obtener_arquetipo_ganaderia,
    "ARC-ENE": obtener_arquetipo_energia,
    "ARC-IND-QUIMICA": obtener_arquetipo_industria_quimica,
    "ARC-IND-METALES": obtener_arquetipo_industria_metales,
    "ARC-OTRAS": obtener_arquetipo_otras_manufactureras,
    "ARC-FIN": obtener_arquetipo_finanzas,
    "ARC-OTROS": obtener_arquetipo_otros_servicios,
}


def _obtener_arquetipo_por_id(arquetipo_id: str):
    """Obtiene un arquetipo sectorial de cualquier sector por su ID."""
    for prefijo, obtenedor in _OBTENEDORES_ARQUETIPO.items():
        if arquetipo_id.startswith(prefijo):
            arq = obtenedor(arquetipo_id)
            if arq is not None:
                return arq
    return None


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
class ResultadoOperacionSectorial:
    operacion: OperacionSectorial
    hecho_id: str
    asiento_propuesto: AsientoPropuesto


def _aplicar_arquetipo_genérico_a_lineas(
    arquetipo,
    datos_operacion: dict[str, Decimal],
) -> AsientoPropuesto:
    """Aplica un arquetipo sectorial genérico generando líneas de asiento."""
    from ..casos_uso.obra import _aplicar_arquetipo_a_lineas as _aplicar
    return _aplicar(arquetipo, datos_operacion)


def registrar_alta_unidad_operativa(
    nucleo: NucleoEpistemicoContable,
    unidad: UnidadOperativaSectorial,
    actor_id: str,
) -> str:
    """Da de alta una unidad operativa sectorial y registra su hecho en el núcleo."""
    if not nucleo:
        raise ErrorOperativoSectorial("Núcleo contable es obligatorio")

    nucleo.registrar_actor(
        Actor(actor_id=actor_id, nombre=actor_id, tipo="HUMANO", rol=Rol.OPERARIO),
        ahora=datetime.now(),
    )
    nucleo.registrar_entidad(
        EntidadContable(
            entidad_id=unidad.unidad_id,
            nombre=unidad.nombre,
            moneda="EUR",
        ),
        actor_id=actor_id,
        ahora=datetime.now(),
    )

    hecho = HechoEconomico(
        hecho_id=f"HE-UOS-{unidad.unidad_id}",
        entidad_id=unidad.unidad_id,
        tipo="UNIDAD_OPERATIVA_ALTA",
        descripcion=f"Alta de unidad operativa sectorial: {unidad.nombre} (IAE {unidad.subdominio_iae_codigo})",
        ocurrido=FechaEconomica(tipo="EXACTA", inicio=datetime.combine(date.today(), datetime.min.time())),
        conocido_en=datetime.now(),
        registrado_en=datetime.now(),
        estado_economico=unidad.activo and "ACTIVA" or "INACTIVA",
        estado_epistemologico=EstadoEpistemologico.DECLARADO,
        partes=(),
        magnitudes=(),
        relaciones={
            "unidad_id": unidad.unidad_id,
            "subdominio_iae": unidad.subdominio_iae_codigo,
        },
    )
    nucleo.registrar_hecho(hecho, actor_id)

    return hecho.hecho_id


def registrar_operacion_sectorial(
    nucleo: NucleoEpistemicoContable,
    operacion: OperacionSectorial,
    actor_id: str,
) -> str:
    """Registra una operación sectorial y su hecho en el núcleo (sin asiento)."""
    if not nucleo:
        raise ErrorOperativoSectorial("Núcleo contable es obligatorio")

    nucleo.registrar_actor(
        Actor(actor_id=actor_id, nombre=actor_id, tipo="HUMANO", rol=Rol.OPERARIO),
        ahora=datetime.now(),
    )
    nucleo.registrar_entidad(
        EntidadContable(
            entidad_id=operacion.operacion_id,
            nombre=f"Operación {operacion.operacion_id} ({operacion.tipo_operacion})",
            moneda="EUR",
        ),
        actor_id=actor_id,
        ahora=datetime.now(),
    )

    fecha = operacion.fecha or date.today()
    importe_total_centimos = operacion.importe_base_centimos + operacion.tipo_iva_centimos
    hecho = HechoEconomico(
        hecho_id=f"HE-OP-{operacion.operacion_id}",
        entidad_id=operacion.operacion_id,
        tipo=f"OPERACION_SECTORIAL_{operacion.tipo_operacion.upper()}",
        descripcion=(
            f"Operación sectorial {operacion.operacion_id} "
            f"({operacion.tipo_operacion}): {importe_total_centimos} EUR"
        ),
        ocurrido=FechaEconomica(tipo="EXACTA", inicio=datetime.combine(fecha, datetime.min.time())),
        conocido_en=datetime.now(),
        registrado_en=datetime.now(),
        estado_economico=operacion.estado,
        estado_epistemologico=EstadoEpistemologico.DECLARADO,
        partes=(),
        relaciones={
            "operacion_id": operacion.operacion_id,
            "unidad_id": operacion.unidad_id,
            "tercero_id": operacion.tercero_id or "",
            "tipo_operacion": operacion.tipo_operacion,
            "estado": operacion.estado,
        },
    )
    nucleo.registrar_hecho(hecho, actor_id)

    return hecho.hecho_id


def contabilizar_operacion_sectorial(
    nucleo: NucleoEpistemicoContable,
    operacion: OperacionSectorial,
    actor_id: str,
    arquetipo_id: str,
) -> ResultadoOperacionSectorial:
    """
    Contabiliza una operación sectorial aplicando el arquetipo sectorial
    indicado (cualquier sector: construcción, comercio, transporte, energía,
    industria, finanzas, servicios, etc.).

    Genera el asiento contable propuesto sobre cuentas PGC existentes, lo
    registra como hecho económico y representación contable propuesta en el
    núcleo.
    """
    if not nucleo:
        raise ErrorOperativoSectorial("Núcleo contable es obligatorio")

    arquetipo = _obtener_arquetipo_por_id(arquetipo_id)
    if arquetipo is None:
        raise ErrorOperativoSectorial(
            f"Arquetipo sectorial no encontrado: {arquetipo_id}"
        )

    datos_operacion = {
        "importe_base": Decimal(operacion.importe_base_centimos) / Decimal(100),
        "tipo_iva": Decimal(operacion.tipo_iva_centimos) / Decimal(100),
    }
    asiento = _aplicar_arquetipo_genérico_a_lineas(arquetipo, datos_operacion)
    if not asiento.cuadra:
        raise ErrorOperativoSectorial(
            f"El asiento del arquetipo {arquetipo.arquetipo_id} no cuadra: "
            f"debe={asiento.importe_total_debe}, haber={asiento.importe_total_haber}"
        )

    nucleo.registrar_actor(
        Actor(actor_id=actor_id, nombre=actor_id, tipo="HUMANO", rol=Rol.OPERARIO),
        ahora=datetime.now(),
    )
    nucleo.registrar_entidad(
        EntidadContable(
            entidad_id=operacion.operacion_id,
            nombre=f"Operación {operacion.operacion_id} ({operacion.tipo_operacion})",
            moneda="EUR",
        ),
        actor_id=actor_id,
        ahora=datetime.now(),
    )

    fecha = operacion.fecha or date.today()
    importe_total_centimos = operacion.importe_base_centimos + operacion.tipo_iva_centimos
    hecho = HechoEconomico(
        hecho_id=f"HE-OP-CONTAB-{operacion.operacion_id}",
        entidad_id=operacion.operacion_id,
        tipo=f"OPERACION_SECTORIAL_CONTABILIZADA_{operacion.tipo_operacion.upper()}",
        descripcion=(
            f"Operación sectorial contabilizada {operacion.operacion_id} "
            f"({operacion.tipo_operacion}): {importe_total_centimos} EUR"
        ),
        ocurrido=FechaEconomica(tipo="EXACTA", inicio=datetime.combine(fecha, datetime.min.time())),
        conocido_en=datetime.now(),
        registrado_en=datetime.now(),
        estado_economico="CONTABILIZADA",
        estado_epistemologico=EstadoEpistemologico.DECLARADO,
        partes=(),
        magnitudes=(
            Magnitud(tipo="importe_base", importe=operacion.importe_base_centimos, moneda="EUR"),
            Magnitud(tipo="importe_iva", importe=operacion.tipo_iva_centimos, moneda="EUR"),
            Magnitud(tipo="importe_total", importe=operacion.importe_base_centimos + operacion.tipo_iva_centimos, moneda="EUR"),
        ),
        relaciones={
            "operacion_id": operacion.operacion_id,
            "unidad_id": operacion.unidad_id,
            "tercero_id": operacion.tercero_id or "",
            "tipo_operacion": operacion.tipo_operacion,
            "arquetipo_aplicado": arquetipo.arquetipo_id,
        },
    )
    nucleo.registrar_hecho(hecho, actor_id)

    autorizacion_id = f"AUT-OP-{operacion.operacion_id}"
    nucleo.autorizaciones[autorizacion_id] = Autorizacion(
        autorizacion_id=autorizacion_id,
        actor_id=actor_id,
        competencia=f"OPERACION_SECTORIAL_{arquetipo_id}",
        alcance="PROPUESTA",
        otorgada_en=datetime.now(),
    )

    representacion = RepresentacionContable(
        representacion_id=f"REP-OP-{operacion.operacion_id}",
        hecho_ids=(hecho.hecho_id,),
        interpretacion_id="",
        decision_id="",
        criterio_ids=(),
        marco="PGC_ESPAÑOL",
        fecha_contable=datetime.combine(fecha, datetime.min.time()),
        lineas=asiento.lineas,
        autorizacion_id=autorizacion_id,
        estado=EstadoRepresentacion.PROPUESTA,
    )

    return ResultadoOperacionSectorial(
        operacion=operacion,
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
