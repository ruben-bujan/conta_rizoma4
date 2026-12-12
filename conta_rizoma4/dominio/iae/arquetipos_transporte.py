# -*- coding: utf-8 -*-
"""
Arquetipos sectoriales de Transporte (IAE División 7, Sección 1ª).
=================================================================

Arquetipos contables para empresas de transporte y comunicaciones que generan
asientos sobre cuentas PGC ya existentes en la suite.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Optional

from .estructura_iae import ArquetipoSectorial


# =============================================================================
# Registro de arquetipos sectoriales de Transporte
# =============================================================================

ARQUETIPOS_TRANSPORTE: dict[str, ArquetipoSectorial] = {
    # -----------------------------------------------------------------------
    # ARC-TRA-SERVICIO — Servicio de transporte (ingreso)
    # -----------------------------------------------------------------------
    "ARC-TRA-SERVICIO": ArquetipoSectorial(
        arquetipo_id="ARC-TRA-SERVICIO",
        subdominio_codigo="7",
        codigo_iae_grupo="720",
        codigo_iae_epigrafe=None,
        nombre="Servicio de transporte",
        descripcion=(
            "Prestación de servicios de transporte de mercancías o viajeros. "
            "Debe: cuenta 430 (clientes). Haber: cuenta 700 (servicios de "
            "transporte) + 4721 (IVA repercutido)."
        ),
        cuentas_debe=("430",),
        cuentas_haber=("700", "4721"),
        campos_requeridos=(
            "importe_base",
            "tipo_iva",
            "fecha_servicio",
            "numero_factura",
            "cliente_id",
            "ruta_origen_destino",
        ),
        requiere_documentacion=True,
        cuenta_especial_nota=None,
    ),

    # -----------------------------------------------------------------------
    # ARC-TRA-COMBUSTIBLE — Combustibles para vehículos de transporte
    # -----------------------------------------------------------------------
    "ARC-TRA-COMBUSTIBLE": ArquetipoSectorial(
        arquetipo_id="ARC-TRA-COMBUSTIBLE",
        subdominio_codigo="7",
        codigo_iae_grupo="720",
        codigo_iae_epigrafe=None,
        nombre="Compra de combustibles para transporte",
        descripcion=(
            "Compra de combustible para la flota de transporte. Debe: cuenta "
            "626 (combustibles y lubricantes) + 4720 (IVA soportado). Haber: "
            "cuenta 400 (proveedores)."
        ),
        cuentas_debe=("626", "4720"),
        cuentas_haber=("400",),
        campos_requeridos=(
            "importe_base",
            "tipo_iva",
            "fecha",
            "numero_factura",
            "proveedor_id",
            "vehiculo_matricula",
            "litros",
        ),
        requiere_documentacion=True,
    ),

    # -----------------------------------------------------------------------
    # ARC-TRA-PEAJES — Peajes de autopista
    # -----------------------------------------------------------------------
    "ARC-TRA-PEAJES": ArquetipoSectorial(
        arquetipo_id="ARC-TRA-PEAJES",
        subdominio_codigo="7",
        codigo_iae_grupo="720",
        codigo_iae_epigrafe=None,
        nombre="Peajes de transporte",
        descripcion=(
            "Pago de peajes en autopistas. Debe: cuenta 622 (otros gastos de "
            "gestión) o 626 (combustibles y lubricantes, si se agrupan) + "
            "4720 (IVA soportado). Haber: cuenta 400 (proveedores) o 570 "
            "(bancos, si es pago directo con tarjeta telemática)."
        ),
        cuentas_debe=("622", "4720"),
        cuentas_haber=("570",),
        campos_requeridos=(
            "importe_base",
            "tipo_iva",
            "fecha",
            "numero_peaje",
            "vehiculo_matricula",
            "autopista",
        ),
        requiere_documentacion=True,
    ),

    # -----------------------------------------------------------------------
    # ARC-TRA-MANTENIMIENTO — Mantenimiento de vehículos
    # -----------------------------------------------------------------------
    "ARC-TRA-MANTENIMIENTO": ArquetipoSectorial(
        arquetipo_id="ARC-TRA-MANTENIMIENTO",
        subdominio_codigo="7",
        codigo_iae_grupo="720",
        codigo_iae_epigrafe=None,
        nombre="Mantenimiento de vehículos de transporte",
        descripcion=(
            "Mantenimiento y reparación de vehículos de transporte. Debe: "
            "cuenta 623 (reparaciones y conservación) + 4720 (IVA soportado). "
            "Haber: cuenta 400 (proveedores)."
        ),
        cuentas_debe=("623", "4720"),
        cuentas_haber=("400",),
        campos_requeridos=(
            "importe_base",
            "tipo_iva",
            "fecha",
            "numero_factura",
            "proveedor_id",
            "vehiculo_matricula",
            "tipo_mantenimiento",
        ),
        requiere_documentacion=True,
    ),

    # -----------------------------------------------------------------------
    # ARC-TRA-COBROCLIENTE — Cobro de cliente de transporte
    # -----------------------------------------------------------------------
    "ARC-TRA-COBROCLIENTE": ArquetipoSectorial(
        arquetipo_id="ARC-TRA-COBROCLIENTE",
        subdominio_codigo="7",
        codigo_iae_grupo="720",
        codigo_iae_epigrafe=None,
        nombre="Cobro a cliente de transporte",
        descripcion=(
            "Cobro de una factura de transporte emitida. Debe: cuenta 570 "
            "(bancos/caja). Haber: cuenta 430 (clientes, abono de deuda)."
        ),
        cuentas_debe=("570",),
        cuentas_haber=("430",),
        campos_requeridos=(
            "importe",
            "fecha_cobro",
            "numero_factura",
            "cliente_id",
            "medio_pago",
        ),
        requiere_documentacion=False,
    ),
}


def obtener_arquetipo_transporte(arquetipo_id: str) -> Optional[ArquetipoSectorial]:
    """Obtiene un arquetipo de transporte por su ID."""
    return ARQUETIPOS_TRANSPORTE.get(arquetipo_id)


def listar_arquetipos_transporte() -> tuple[ArquetipoSectorial, ...]:
    """Lista todos los arquetipos de transporte."""
    return tuple(ARQUETIPOS_TRANSPORTE.values())


def verificar_cuadratura_arquetipo_transporte(arq: ArquetipoSectorial) -> bool:
    """Verifica que el arquetipo tenga doble entrada cuadrada."""
    return bool(arq.cuentas_debe) and bool(arq.cuentas_haber)
