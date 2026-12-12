# -*- coding: utf-8 -*-
"""
Arquetipos sectoriales de Comercio (IAE División 6, Sección 1ª).
================================================================

Arquetipos contables para empresas de comercio (al por mayor y al por menor,
restaurantes, hospedaje, reparaciones) que generan asientos sobre cuentas PGC
ya existentes en la suite.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Optional

from .estructura_iae import ArquetipoSectorial


# =============================================================================
# Registro de arquetipos sectoriales de Comercio
# =============================================================================

ARQUETIPOS_COMERCIO: dict[str, ArquetipoSectorial] = {
    # -----------------------------------------------------------------------
    # ARC-COM-VENTA — Venta de mercaderías (ingreso)
    # -----------------------------------------------------------------------
    "ARC-COM-VENTA": ArquetipoSectorial(
        arquetipo_id="ARC-COM-VENTA",
        subdominio_codigo="6",
        codigo_iae_grupo="610",
        codigo_iae_epigrafe=None,
        nombre="Venta de mercaderías",
        descripcion=(
            "Venta de bienes comercializados. Debe: cuenta 430 (clientes). "
            "Haber: cuenta 700 (ventas de mercaderías) + 4721 (IVA repercutido)."
        ),
        cuentas_debe=("430",),
        cuentas_haber=("700", "4721"),
        campos_requeridos=(
            "importe_base",
            "tipo_iva",
            "fecha_factura",
            "numero_factura",
            "cliente_id",
        ),
        requiere_documentacion=True,
        cuenta_especial_nota=None,
    ),

    # -----------------------------------------------------------------------
    # ARC-COM-COMPRA — Compra de mercaderías (gasto)
    # -----------------------------------------------------------------------
    "ARC-COM-COMPRA": ArquetipoSectorial(
        arquetipo_id="ARC-COM-COMPRA",
        subdominio_codigo="6",
        codigo_iae_grupo="610",
        codigo_iae_epigrafe=None,
        nombre="Compra de mercaderías",
        descripcion=(
            "Compra de bienes para reventa. Debe: cuenta 600 (compras) + "
            "4720 (IVA soportado). Haber: cuenta 400 (proveedores)."
        ),
        cuentas_debe=("600", "4720"),
        cuentas_haber=("400",),
        campos_requeridos=(
            "importe_base",
            "tipo_iva",
            "fecha_factura",
            "numero_factura",
            "proveedor_id",
        ),
        requiere_documentacion=True,
    ),

    # -----------------------------------------------------------------------
    # ARC-COM-DEVOLUCION-VENTA — Devolución de venta
    # -----------------------------------------------------------------------
    "ARC-COM-DEVOLUCION-VENTA": ArquetipoSectorial(
        arquetipo_id="ARC-COM-DEVOLUCION-VENTA",
        subdominio_codigo="6",
        codigo_iae_grupo="610",
        codigo_iae_epigrafe=None,
        nombre="Devolución de venta",
        descripcion=(
            "Devolución de mercaderías vendidas. Debe: cuenta 700 (ventas, "
            "en negativo vía haber inverso) + 4720 (IVA soportado, se "
            "recupera el IVA repercutido). Haber: cuenta 430 (clientes, "
            "abono) + 4721 (IVA repercutido, reversión)."
        ),
        cuentas_debe=("700", "4720"),
        cuentas_haber=("430", "4721"),
        campos_requeridos=(
            "importe_base",
            "tipo_iva",
            "fecha_devolucion",
            "numero_factura_origen",
            "cliente_id",
        ),
        requiere_documentacion=True,
    ),

    # -----------------------------------------------------------------------
    # ARC-COM-DEVOLUCION-COMPRA — Devolución de compra
    # -----------------------------------------------------------------------
    "ARC-COM-DEVOLUCION-COMPRA": ArquetipoSectorial(
        arquetipo_id="ARC-COM-DEVOLUCION-COMPRA",
        subdominio_codigo="6",
        codigo_iae_grupo="610",
        codigo_iae_epigrafe=None,
        nombre="Devolución de compra",
        descripcion=(
            "Devolución de mercaderías compradas. Debe: cuenta 400 "
            "(proveedores, abono). Haber: cuenta 600 (compras, reversión) + "
            "4721 (IVA repercutido, se devuelve el IVA soportado)."
        ),
        cuentas_debe=("400",),
        cuentas_haber=("600", "4721"),
        campos_requeridos=(
            "importe_base",
            "tipo_iva",
            "fecha_devolucion",
            "numero_factura_origen",
            "proveedor_id",
        ),
        requiere_documentacion=True,
    ),

    # -----------------------------------------------------------------------
    # ARC-COM-COBRACLIENTE — Cobro de cliente (tesorería)
    # -----------------------------------------------------------------------
    "ARC-COM-COBRACLIENTE": ArquetipoSectorial(
        arquetipo_id="ARC-COM-COBRACLIENTE",
        subdominio_codigo="6",
        codigo_iae_grupo="610",
        codigo_iae_epigrafe=None,
        nombre="Cobro a cliente",
        descripcion=(
            "Cobro de una factura emitida. Debe: cuenta 570 (bancos/caja). "
            "Haber: cuenta 430 (clientes, abono de deuda)."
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


def obtener_arquetipo_comercio(arquetipo_id: str) -> Optional[ArquetipoSectorial]:
    """Obtiene un arquetipo de comercio por su ID."""
    return ARQUETIPOS_COMERCIO.get(arquetipo_id)


def listar_arquetipos_comercio() -> tuple[ArquetipoSectorial, ...]:
    """Lista todos los arquetipos de comercio."""
    return tuple(ARQUETIPOS_COMERCIO.values())


def verificar_cuadratura_arquetipo_comercio(arq: ArquetipoSectorial) -> bool:
    """Verifica que el arquetipo tenga doble entrada cuadrada."""
    return bool(arq.cuentas_debe) and bool(arq.cuentas_haber)
