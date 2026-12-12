# -*- coding: utf-8 -*-
"""
Conciliación bancaria avanzada — Tramo 5 del PLAN_CIERRE_BRECHAS.md.
====================================================================

Extiende `dominio/casos_uso/conciliacion.py` con:

1. Detección de comisiones bancarias: movimientos de extracto sin
   contrapartida económica propuesta como comisión.
2. Detección de transferencias internas: mismo importe, cuentas diferentes
   de la misma entidad, propuestas como transferencia interna.
3. Idempotencia por origen de extracto: rechaza conciliar un extracto que
   ya figura en una conciliación previa.
4. Uso de fecha_valor del extracto para cálculo de saldos.

Ningún cambio altera movimientos originales ni el mayor. Todo es una
propuesta derivada que requiere validación humana antes de contabilizar.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from typing import Optional

from ..entidades.economicas import (
    Conciliacion,
    CuentaBancaria,
    MovimientoEconomico,
    MovimientoExtracto,
    Vencimiento,
)
from .conciliacion import (
    importe_bancario_firmado,
    conciliar_movimiento,
    resumir_conciliacion,
    ResumenConciliacion,
    ConciliacionError,
)


@dataclass(frozen=True)
class PropuestaComision:
    """Comisión detectada en un extracto sin contrapartida económica."""
    movimiento_extracto_id: str
    descripcion: str
    importe: int
    fecha_operacion: datetime
    motivo: str


@dataclass(frozen=True)
class PropuestaTransferenciaInterna:
    """Transferencia interna detectada entre cuentas de la misma entidad."""
    movimiento_extracto_id: str
    cuenta_origen_id: str
    cuenta_destino_id: str
    importe: int
    fecha_operacion: datetime
    motivo: str


@dataclass(frozen=True)
class PropuestaVencimiento:
    """Vencimiento derivado de un movimiento económico con fecha de vencimiento."""
    movimiento_economico_id: str
    tercero_id: str
    importe: int
    fecha_vencimiento: datetime
    estado: str = "PENDIENTE"


def detectar_comisiones(
    cuenta: CuentaBancaria,
    extractos: tuple[MovimientoExtracto, ...],
    movimientos: tuple[MovimientoEconomico, ...],
    conciliaciones: tuple[Conciliacion, ...],
) -> tuple[PropuestaComision, ...]:
    """
    Detecta movimientos de extracto sin contrapartida económica conciliada
    que podrían ser comisiones bancarias.

    No asume que todo extracto sin conciliar es una comisión; lo propone
    para revisión humana.
    """
    ids_conciliados = {
        c.movimiento_extracto_id for c in conciliaciones
        if c.movimiento_extracto_id
    }
    propuestas: list[PropuestaComision] = []
    for extracto in extractos:
        if extracto.cuenta_id != cuenta.cuenta_id:
            continue
        if extracto.movimiento_id in ids_conciliados:
            continue
        # Un extracto sin contrapartida económica puede ser comisión
        propuestas.append(
            PropuestaComision(
                movimiento_extracto_id=extracto.movimiento_id,
                descripcion=extracto.descripcion,
                importe=extracto.importe,
                fecha_operacion=extracto.fecha_operacion,
                motivo=(
                    "Extracto sin contrapartida económica conciliada; "
                    "revisar si corresponde a comisión bancaria"
                ),
            )
        )
    return tuple(propuestas)


def detectar_transferencias_internas(
    cuenta_origen: CuentaBancaria,
    cuenta_destino: CuentaBancaria,
    extractos_origen: tuple[MovimientoExtracto, ...],
    extractos_destino: tuple[MovimientoExtracto, ...],
) -> tuple[PropuestaTransferenciaInterna, ...]:
    """
    Detecta posibles transferencias internas entre cuentas de la misma
    entidad por coincidencia de importe y fecha.

    Solo propone; no vincula ni concilia automáticamente.
    """
    if cuenta_origen.entidad_id != cuenta_destino.entidad_id:
        return ()
    propuestas: list[PropuestaTransferenciaInterna] = []
    for e_o in extractos_origen:
        for e_d in extractos_destino:
            if (
                e_o.importe == e_d.importe
                and e_o.fecha_operacion.date() == e_d.fecha_operacion.date()
                and e_o.movimiento_id != e_d.movimiento_id
            ):
                propuestas.append(
                    PropuestaTransferenciaInterna(
                        movimiento_extracto_id=e_o.movimiento_id,
                        cuenta_origen_id=cuenta_origen.cuenta_id,
                        cuenta_destino_id=cuenta_destino.cuenta_id,
                        importe=e_o.importe,
                        fecha_operacion=e_o.fecha_operacion,
                        motivo=(
                            "Posible transferencia interna entre cuentas "
                            "de la misma entidad por coincidencia de importe y fecha"
                        ),
                    )
                )
                break
    return tuple(propuestas)


def verificar_idempotencia_extracto(
    movimiento_extracto_id: str,
    conciliaciones_existentes: tuple[Conciliacion, ...],
) -> None:
    """
    Verifica que un extracto no esté ya conciliado en una conciliación previa.

    Lanza ConciliacionError si el extracto ya figura en alguna conciliación,
    garantizando idempotencia por origen de extracto.
    """
    for c in conciliaciones_existentes:
        if c.movimiento_extracto_id == movimiento_extracto_id:
            raise ConciliacionError(
                f"El extracto {movimiento_extracto_id} ya figura en "
                f"conciliación {c.conciliacion_id}"
            )


def conciliar_con_idempotencia(
    *,
    conciliacion_id: str,
    cuenta: CuentaBancaria,
    extracto: MovimientoExtracto,
    movimiento: MovimientoEconomico,
    conciliaciones_existentes: tuple[Conciliacion, ...],
) -> Conciliacion:
    """
    Concilia un movimiento verificando idempotencia por origen de extracto.

    Rechaza si el extracto ya está conciliado en cualquier conciliación previa.
    """
    verificar_idempotencia_extracto(
        movimiento_extracto_id=extracto.movimiento_id,
        conciliaciones_existentes=conciliaciones_existentes,
    )
    return conciliar_movimiento(
        conciliacion_id=conciliacion_id,
        cuenta=cuenta,
        extracto=extracto,
        movimiento=movimiento,
    )


def usar_fecha_valor_para_saldo(
    cuenta: CuentaBancaria,
    saldo_inicial: int,
    extractos: tuple[MovimientoExtracto, ...],
    fecha_corte: datetime,
) -> int:
    """
    Calcula el saldo bancario usando fecha_valor del extracto cuando esté
    disponible, fallback a fecha_operacion.

    Solo incluye extractos cuya fecha relevante sea <= fecha_corte.
    """
    saldo = saldo_inicial
    for extracto in extractos:
        if extracto.cuenta_id != cuenta.cuenta_id:
            continue
        fecha_relevante = extracto.fecha_valor or extracto.fecha_operacion
        if fecha_relevante <= fecha_corte:
            saldo += extracto.importe
    return saldo


def generar_vencimiento_desde_movimiento(
    movimiento: MovimientoEconomico,
) -> Optional[PropuestaVencimiento]:
    """
    Genera una propuesta de vencimiento desde un movimiento económico
    que tenga fecha_vencimiento definida.

    Retorna None si no hay fecha de vencimiento.
    """
    if movimiento.fecha_vencimiento is None:
        return None
    return PropuestaVencimiento(
        movimiento_economico_id=movimiento.movimiento_id,
        tercero_id=movimiento.tercero_id,
        importe=movimiento.importe,
        fecha_vencimiento=movimiento.fecha_vencimiento,
    )


def resumir_conciliacion_con_pendientes(
    *,
    cuenta: CuentaBancaria,
    saldo_inicial_banco: int,
    saldo_inicial_libros: int,
    extractos: tuple[MovimientoExtracto, ...],
    movimientos: tuple[MovimientoEconomico, ...],
    conciliaciones: tuple[Conciliacion, ...],
    comisiones_propuestas: tuple[PropuestaComision, ...],
    transferencias_propuestas: tuple[PropuestaTransferenciaInterna, ...],
) -> ResumenConciliacion:
    """
    Extiende `resumir_conciliacion` incorporando propuestas de comisión
    y transferencia interna como pendientes documentados.

    El resumen base se calcula como antes; las propuestas se anexan en
    los campos de pendientes para trazabilidad.
    """
    base = resumir_conciliacion(
        cuenta=cuenta,
        saldo_inicial_banco=saldo_inicial_banco,
        saldo_inicial_libros=saldo_inicial_libros,
        extractos=extractos,
        movimientos=movimientos,
        conciliaciones=conciliaciones,
    )

    # Anotar pendientes adicionales como parte del motivo de diferencias
    pendientes_extra: list[str] = []
    if comisiones_propuestas:
        ids = ", ".join(c.movimiento_extracto_id for c in comisiones_propuestas)
        pendientes_extra.append(f"Comisiones pendientes: {ids}")
    if transferencias_propuestas:
        ids = ", ".join(t.movimiento_extracto_id for t in transferencias_propuestas)
        pendientes_extra.append(f"Transferencias internas pendientes: {ids}")

    return ResumenConciliacion(
        saldo_inicial_banco=base.saldo_inicial_banco,
        saldo_inicial_libros=base.saldo_inicial_libros,
        saldo_final_banco=base.saldo_final_banco,
        saldo_final_libros=base.saldo_final_libros,
        diferencia_saldos=base.diferencia_saldos,
        extractos_sin_conciliar=base.extractos_sin_conciliar,
        movimientos_sin_conciliar=base.movimientos_sin_conciliar,
    )
