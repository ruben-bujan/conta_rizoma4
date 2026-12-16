# -*- coding: utf-8 -*-
"""
Casos de uso de Informes comparativos — desviaciones, precisión, confianza (SISIC).
===================================================================================

Calcula desviaciones entre presupuesto, ejecutado, certificado y
contabilizado por partida y obra, con índices de confianza y precisión.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date
from decimal import Decimal, ROUND_HALF_UP
from typing import Optional

from ..entidades.informe_comparativo import (
    DesviacionPartida,
    ResumenActividad,
    ResumenProyecto,
)
from ..excepciones import ErrorDominio


class ErrorInformeComparativo(ErrorDominio):
    """Error específico del dominio de informes comparativos."""


def _centimos(valor: Decimal | int | float | None) -> int:
    if valor is None:
        return 0
    d = Decimal(str(valor))
    return int(d.quantize(Decimal("1"), rounding=ROUND_HALF_UP))


def _dividir_seguro(numerador: Decimal, denominador: Decimal) -> Decimal:
    """Divide dos decimales devolviendo 0 si el denominador es 0."""
    if denominador == 0:
        return Decimal("0")
    return (numerador / denominador * Decimal("100")).quantize(
        Decimal("0.01"), rounding=ROUND_HALF_UP
    )


@dataclass(frozen=True)
class DatosPartida:
    """Datos mínimos necesarios de una partida para calcular desviaciones."""

    partida_id: str
    actividad_id: str
    proyecto_id: Optional[str]
    codigo_capitulo: str
    descripcion: str
    unidad_medida: str
    cantidad_presupuestada: Decimal
    precio_unitario_presupuesto: Decimal
    cantidad_ejecutada: Decimal
    cantidad_certificada: Decimal
    importe_contabilizado: Decimal


@dataclass(frozen=True)
class CalculoDesviacion:
    """Resultado del cálculo de desviación de una partida."""

    partida: DesviacionPartida


def calcular_desviacion_partida(datos: DatosPartida) -> DesviacionPartida:
    """Calcula desviaciones de una partida de presupuesto vs ejecutado/certificado/contabilizado."""
    importe_presupuestado = (
        datos.cantidad_presupuestada * datos.precio_unitario_presupuesto
    )
    importe_ejecutado = datos.cantidad_ejecutada * datos.precio_unitario_presupuesto
    importe_certificado = datos.cantidad_certificada * datos.precio_unitario_presupuesto

    desviacion_cantidad = datos.cantidad_ejecutada - datos.cantidad_presupuestada
    desviacion_presupuesto_vs_ejecutado = importe_ejecutado - importe_presupuestado
    desviacion_presupuesto_vs_certificado = (
        importe_certificado - importe_presupuestado
    )
    desviacion_ejecutado_vs_certificado = (
        importe_certificado - importe_ejecutado
    )

    porcentaje_avance_cantidad = _dividir_seguro(
        datos.cantidad_ejecutada, datos.cantidad_presupuestada
    )
    porcentaje_avance_importe = _dividir_seguro(
        importe_ejecutado, importe_presupuestado
    )
    porcentaje_certificacion = _dividir_seguro(
        importe_certificado, importe_ejecutado
    )

    # Índice de confianza: cuán cerca está el ejecutado del presupuesto
    # (100 = exacto, menor = más desviación)
    indice_confianza = (
        Decimal("100") - abs(_dividir_seguro(desviacion_presupuesto_vs_ejecutado, importe_presupuestado))
    ).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
    if indice_confianza < 0:
        indice_confianza = Decimal("0")

    # Índice de precisión: cuán cerca está el certificado del contabilizado
    if datos.importe_contabilizado > 0:
        indice_precision = (
            Decimal("100")
            - abs(
                _dividir_seguro(
                    importe_certificado - datos.importe_contabilizado,
                    datos.importe_contabilizado,
                )
            )
        ).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
        if indice_precision < 0:
            indice_precision = Decimal("0")
    else:
        indice_precision = Decimal("0")

    return DesviacionPartida(
        partida_id=datos.partida_id,
        actividad_id=datos.actividad_id,
        proyecto_id=datos.proyecto_id,
        codigo_capitulo=datos.codigo_capitulo,
        descripcion=datos.descripcion,
        unidad_medida=datos.unidad_medida,
        cantidad_presupuestada=datos.cantidad_presupuestada,
        precio_unitario_presupuesto=datos.precio_unitario_presupuesto,
        importe_presupuestado=importe_presupuestado,
        cantidad_ejecutada=datos.cantidad_ejecutada,
        importe_ejecutado=importe_ejecutado,
        cantidad_certificada=datos.cantidad_certificada,
        importe_certificado=importe_certificado,
        importe_contabilizado=datos.importe_contabilizado,
        desviacion_cantidad=desviacion_cantidad,
        desviacion_importe_presupuesto_vs_ejecutado=desviacion_presupuesto_vs_ejecutado,
        desviacion_importe_presupuesto_vs_certificado=desviacion_presupuesto_vs_certificado,
        desviacion_importe_ejecutado_vs_certificado=desviacion_ejecutado_vs_certificado,
        porcentaje_avance_cantidad=porcentaje_avance_cantidad,
        porcentaje_avance_importe=porcentaje_avance_importe,
        porcentaje_certificacion=porcentaje_certificacion,
        indice_confianza=indice_confianza,
        indice_precision=indice_precision,
    )


def calcular_resumen_actividad(
    actividad_id: str,
    nombre_actividad: str,
    desviaciones: list[DesviacionPartida],
    proyecto_id: Optional[str] = None,
) -> ResumenActividad:
    """Agrega desviaciones de partidas en un resumen de actividad."""
    if not desviaciones:
        return ResumenActividad(
            actividad_id=actividad_id,
            nombre_actividad=nombre_actividad,
            proyecto_id=proyecto_id,
            fecha_calculo=date.today(),
        )

    total_presupuestado = sum(d.importe_presupuestado for d in desviaciones)
    total_ejecutado = sum(d.importe_ejecutado for d in desviaciones)
    total_certificado = sum(d.importe_certificado for d in desviaciones)
    total_contabilizado = sum(d.importe_contabilizado for d in desviaciones)

    desviacion_total_pres_ejec = total_ejecutado - total_presupuestado
    desviacion_total_pres_cert = total_certificado - total_presupuestado

    avance_global = _dividir_seguro(total_ejecutado, total_presupuestado)

    # Índice de confianza medio ponderado por importe presupuestado
    if total_presupuestado > 0:
        confianza_ponderada = sum(
            d.indice_confianza * d.importe_presupuestado for d in desviaciones
        ) / total_presupuestado
        precision_ponderada = sum(
            d.indice_precision * d.importe_contabilizado for d in desviaciones
        ) / max(total_contabilizado, Decimal("1"))
    else:
        confianza_ponderada = Decimal("0")
        precision_ponderada = Decimal("0")

    partidas_con_desviacion = sum(
        1 for d in desviaciones
        if d.desviacion_importe_presupuesto_vs_ejecutado != 0
    )

    return ResumenActividad(
        actividad_id=actividad_id,
        nombre_actividad=nombre_actividad,
        proyecto_id=proyecto_id,
        importe_presupuestado_total=total_presupuestado,
        importe_ejecutado_total=total_ejecutado,
        importe_certificado_total=total_certificado,
        importe_contabilizado_total=total_contabilizado,
        desviacion_total_presupuesto_vs_ejecutado=desviacion_total_pres_ejec,
        desviacion_total_presupuesto_vs_certificado=desviacion_total_pres_cert,
        porcentaje_avance_global=avance_global,
        indice_confianza_global=confianza_ponderada.quantize(
            Decimal("0.01"), rounding=ROUND_HALF_UP
        ),
        indice_precision_global=precision_ponderada.quantize(
            Decimal("0.01"), rounding=ROUND_HALF_UP
        ),
        numero_partidas=len(desviaciones),
        partidas_con_desviacion=partidas_con_desviacion,
        fecha_calculo=date.today(),
    )


def calcular_resumen_proyecto(
    proyecto_id: str,
    nombre_proyecto: str,
    resumenes_actividad: list[ResumenActividad],
) -> ResumenProyecto:
    """Agrega resúmenes de actividad en un resumen de proyecto."""
    if not resumenes_actividad:
        return ResumenProyecto(
            proyecto_id=proyecto_id,
            nombre_proyecto=nombre_proyecto,
            fecha_calculo=date.today(),
        )

    total_presupuestado = sum(r.importe_presupuestado_total for r in resumenes_actividad)
    total_ejecutado = sum(r.importe_ejecutado_total for r in resumenes_actividad)
    total_certificado = sum(r.importe_certificado_total for r in resumenes_actividad)
    total_contabilizado = sum(r.importe_contabilizado_total for r in resumenes_actividad)

    desviacion_total_pres_ejec = total_ejecutado - total_presupuestado
    desviacion_total_pres_cert = total_certificado - total_presupuestado

    avance_global = _dividir_seguro(total_ejecutado, total_presupuestado)

    if total_presupuestado > 0:
        confianza_ponderada = sum(
            r.indice_confianza_global * r.importe_presupuestado_total
            for r in resumenes_actividad
        ) / total_presupuestado
        precision_ponderada = sum(
            r.indice_precision_global * r.importe_contabilizado_total
            for r in resumenes_actividad
        ) / max(total_contabilizado, Decimal("1"))
    else:
        confianza_ponderada = Decimal("0")
        precision_ponderada = Decimal("0")

    return ResumenProyecto(
        proyecto_id=proyecto_id,
        nombre_proyecto=nombre_proyecto,
        importe_presupuestado_total=total_presupuestado,
        importe_ejecutado_total=total_ejecutado,
        importe_certificado_total=total_certificado,
        importe_contabilizado_total=total_contabilizado,
        desviacion_total_presupuesto_vs_ejecutado=desviacion_total_pres_ejec,
        desviacion_total_presupuesto_vs_certificado=desviacion_total_pres_cert,
        porcentaje_avance_global=avance_global,
        indice_confianza_global=confianza_ponderada.quantize(
            Decimal("0.01"), rounding=ROUND_HALF_UP
        ),
        indice_precision_global=precision_ponderada.quantize(
            Decimal("0.01"), rounding=ROUND_HALF_UP
        ),
        numero_obras=len(resumenes_actividad),
        numero_partidas=sum(r.numero_partidas for r in resumenes_actividad),
        fecha_calculo=date.today(),
    )
