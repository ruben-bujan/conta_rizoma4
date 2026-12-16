# -*- coding: utf-8 -*-
"""Endpoints de Informes comparativos — desviaciones, precisión, confianza (SISIC)."""
from __future__ import annotations

from datetime import date
from decimal import Decimal
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel

from ...dominio.casos_uso.informe_comparativo import (
    calcular_desviacion_partida,
    calcular_resumen_actividad,
    calcular_resumen_proyecto,
    DatosPartida,
)
from .auth import requerir_usuario


router_informes = APIRouter(prefix="/informes-comparativos", tags=["informes_comparativos"])


class PartidaDatosIn(BaseModel):
    partida_id: str
    actividad_id: str
    proyecto_id: str | None = None
    codigo_capitulo: str
    descripcion: str
    unidad_medida: str
    cantidad_presupuestada: Decimal
    precio_unitario_presupuesto: Decimal
    cantidad_ejecutada: Decimal
    cantidad_certificada: Decimal
    importe_contabilizado: Decimal


class ResumenActividadIn(BaseModel):
    actividad_id: str
    nombre_actividad: str
    proyecto_id: str | None = None


class ResumenProyectoIn(BaseModel):
    proyecto_id: str
    nombre_proyecto: str


@router_informes.post("/desviacion-partida", status_code=201)
def desviacion_partida(
    entrada: PartidaDatosIn,
    usuario: dict = Depends(requerir_usuario),
):
    datos = DatosPartida(
        partida_id=entrada.partida_id,
        actividad_id=entrada.actividad_id,
        proyecto_id=entrada.proyecto_id,
        codigo_capitulo=entrada.codigo_capitulo,
        descripcion=entrada.descripcion,
        unidad_medida=entrada.unidad_medida,
        cantidad_presupuestada=entrada.cantidad_presupuestada,
        precio_unitario_presupuesto=entrada.precio_unitario_presupuesto,
        cantidad_ejecutada=entrada.cantidad_ejecutada,
        cantidad_certificada=entrada.cantidad_certificada,
        importe_contabilizado=entrada.importe_contabilizado,
    )
    resultado = calcular_desviacion_partida(datos)
    partida = resultado.partida
    return {
        "partida_id": partida.partida_id,
        "actividad_id": partida.actividad_id,
        "proyecto_id": partida.proyecto_id,
        "codigo_capitulo": partida.codigo_capitulo,
        "descripcion": partida.descripcion,
        "importe_presupuestado": float(partida.importe_presupuestado),
        "importe_ejecutado": float(partida.importe_ejecutado),
        "importe_certificado": float(partida.importe_certificado),
        "importe_contabilizado": float(partida.importe_contabilizado),
        "desviacion_importe_presupuesto_vs_ejecutado": float(partida.desviacion_importe_presupuesto_vs_ejecutado),
        "desviacion_importe_presupuesto_vs_certificado": float(partida.desviacion_importe_presupuesto_vs_certificado),
        "porcentaje_avance_importe": float(partida.porcentaje_avance_importe),
        "porcentaje_certificacion": float(partida.porcentaje_certificacion),
        "indice_confianza": float(partida.indice_confianza),
        "indice_precision": float(partida.indice_precision),
    }


@router_informes.post("/resumen-actividad", status_code=201)
def resumen_actividad(
    entrada: ResumenActividadIn,
    desviaciones: list[PartidaDatosIn],
    usuario: dict = Depends(requerir_usuario),
):
    partidas = [
        calcular_desviacion_partida(DatosPartida(
            partida_id=d.partida_id,
            actividad_id=d.actividad_id,
            proyecto_id=d.proyecto_id,
            codigo_capitulo=d.codigo_capitulo,
            descripcion=d.descripcion,
            unidad_medida=d.unidad_medida,
            cantidad_presupuestada=d.cantidad_presupuestada,
            precio_unitario_presupuesto=d.precio_unitario_presupuesto,
            cantidad_ejecutada=d.cantidad_ejecutada,
            cantidad_certificada=d.cantidad_certificada,
            importe_contabilizado=d.importe_contabilizado,
        )).partida
        for d in desviaciones
    ]
    resumen = calcular_resumen_actividad(
        actividad_id=entrada.actividad_id,
        nombre_actividad=entrada.nombre_actividad,
        desviaciones=partidas,
        proyecto_id=entrada.proyecto_id,
    )
    return {
        "actividad_id": resumen.actividad_id,
        "nombre_actividad": resumen.nombre_actividad,
        "proyecto_id": resumen.proyecto_id,
        "importe_presupuestado_total": float(resumen.importe_presupuestado_total),
        "importe_ejecutado_total": float(resumen.importe_ejecutado_total),
        "importe_certificado_total": float(resumen.importe_certificado_total),
        "importe_contabilizado_total": float(resumen.importe_contabilizado_total),
        "desviacion_total_presupuesto_vs_ejecutado": float(resumen.desviacion_total_presupuesto_vs_ejecutado),
        "desviacion_total_presupuesto_vs_certificado": float(resumen.desviacion_total_presupuesto_vs_certificado),
        "porcentaje_avance_global": float(resumen.porcentaje_avance_global),
        "indice_confianza_global": float(resumen.indice_confianza_global),
        "indice_precision_global": float(resumen.indice_precision_global),
        "numero_partidas": resumen.numero_partidas,
        "partidas_con_desviacion": resumen.partidas_con_desviacion,
        "fecha_calculo": resumen.fecha_calculo.isoformat() if resumen.fecha_calculo else None,
    }


@router_informes.post("/resumen-proyecto", status_code=201)
def resumen_proyecto(
    entrada: ResumenProyectoIn,
    resumenes_actividad: list[ResumenActividadIn],
    desviaciones_por_actividad: dict[str, list[PartidaDatosIn]],
    usuario: dict = Depends(requerir_usuario),
):
    resumenes = []
    for ra in resumenes_actividad:
        divs = desviaciones_por_actividad.get(ra.actividad_id, [])
        partidas = [
            calcular_desviacion_partida(DatosPartida(
                partida_id=d.partida_id,
                actividad_id=d.actividad_id,
                proyecto_id=d.proyecto_id,
                codigo_capitulo=d.codigo_capitulo,
                descripcion=d.descripcion,
                unidad_medida=d.unidad_medida,
                cantidad_presupuestada=d.cantidad_presupuestada,
                precio_unitario_presupuesto=d.precio_unitario_presupuesto,
                cantidad_ejecutada=d.cantidad_ejecutada,
                cantidad_certificada=d.cantidad_certificada,
                importe_contabilizado=d.importe_contabilizado,
            )).partida
            for d in divs
        ]
        resumenes.append(
            calcular_resumen_actividad(
                actividad_id=ra.actividad_id,
                nombre_actividad=ra.nombre_actividad,
                desviaciones=partidas,
                proyecto_id=entrada.proyecto_id,
            )
        )
    resumen = calcular_resumen_proyecto(
        proyecto_id=entrada.proyecto_id,
        nombre_proyecto=entrada.nombre_proyecto,
        resumenes_actividad=resumenes,
    )
    return {
        "proyecto_id": resumen.proyecto_id,
        "nombre_proyecto": resumen.nombre_proyecto,
        "importe_presupuestado_total": float(resumen.importe_presupuestado_total),
        "importe_ejecutado_total": float(resumen.importe_ejecutado_total),
        "importe_certificado_total": float(resumen.importe_certificado_total),
        "importe_contabilizado_total": float(resumen.importe_contabilizado_total),
        "desviacion_total_presupuesto_vs_ejecutado": float(resumen.desviacion_total_presupuesto_vs_ejecutado),
        "desviacion_total_presupuesto_vs_certificado": float(resumen.desviacion_total_presupuesto_vs_certificado),
        "porcentaje_avance_global": float(resumen.porcentaje_avance_global),
        "indice_confianza_global": float(resumen.indice_confianza_global),
        "indice_precision_global": float(resumen.indice_precision_global),
        "numero_actividades": resumen.numero_obras,
        "numero_partidas": resumen.numero_partidas,
        "fecha_calculo": resumen.fecha_calculo.isoformat() if resumen.fecha_calculo else None,
    }
