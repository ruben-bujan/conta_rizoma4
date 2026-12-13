# -*- coding: utf-8 -*-
"""
Arquetipos sectoriales de Ganadería independiente (IAE División 0, Sección 1ª).
================================================================================

Arquetipos contables para ganadería independiente que generan asientos sobre
cuentas PGC ya existentes en la suite, sin crear cuentas nuevas.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Optional

from .estructura_iae import ArquetipoSectorial


# =============================================================================
# Registro de arquetipos sectoriales de Ganadería independiente
# =============================================================================

ARQUETIPOS_GANADERIA: dict[str, ArquetipoSectorial] = {
    # -----------------------------------------------------------------------
    # ARC-GAN-VENTA — Venta de ganado y productos (ingreso)
    # -----------------------------------------------------------------------
    "ARC-GAN-VENTA": ArquetipoSectorial(
        arquetipo_id="ARC-GAN-VENTA",
        subdominio_codigo="0",
        codigo_iae_grupo="010",
        codigo_iae_epigrafe=None,
        nombre="Venta de ganado y productos ganaderos",
        descripcion=(
            "Venta de animales y productos de ganadería. Debe: cuenta 430 "
            "(clientes). Haber: cuenta 700 (ventas de mercaderías) + 4721 "
            "(IVA repercutido)."
        ),
        cuentas_debe=("430",),
        cuentas_haber=("700", "4721"),
        campos_requeridos=(
            "importe_base",
            "tipo_iva",
            "fecha_venta",
            "numero_factura",
            "cliente_id",
        ),
        requiere_documentacion=True,
        cuenta_especial_nota=None,
    ),

    # -----------------------------------------------------------------------
    # ARC-GAN-COMPRA — Compra de ganado, pienso y suministros (gasto)
    # -----------------------------------------------------------------------
    "ARC-GAN-COMPRA": ArquetipoSectorial(
        arquetipo_id="ARC-GAN-COMPRA",
        subdominio_codigo="0",
        codigo_iae_grupo="010",
        codigo_iae_epigrafe=None,
        nombre="Compra de ganado, pienso y suministros",
        descripcion=(
            "Compra de ganado, pienso, medicamentos veterinarios y otros "
            "suministros. Debe: cuenta 600 (compras) + 4720 (IVA soportado). "
            "Haber: cuenta 400 (proveedores)."
        ),
        cuentas_debe=("600", "4720"),
        cuentas_haber=("400",),
        campos_requeridos=(
            "importe_base",
            "tipo_iva",
            "fecha_compra",
            "numero_factura",
            "proveedor_id",
        ),
        requiere_documentacion=True,
        cuenta_especial_nota=None,
    ),

    # -----------------------------------------------------------------------
    # ARC-GAN-COBRACLIENTE — Cobro a cliente (tesorería)
    # -----------------------------------------------------------------------
    "ARC-GAN-COBRACLIENTE": ArquetipoSectorial(
        arquetipo_id="ARC-GAN-COBRACLIENTE",
        subdominio_codigo="0",
        codigo_iae_grupo="010",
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
        cuenta_especial_nota=None,
    ),

    # -----------------------------------------------------------------------
    # ARC-GAN-PAGOPROVEEDOR — Pago a proveedor (tesorería)
    # -----------------------------------------------------------------------
    "ARC-GAN-PAGOPROVEEDOR": ArquetipoSectorial(
        arquetipo_id="ARC-GAN-PAGOPROVEEDOR",
        subdominio_codigo="0",
        codigo_iae_grupo="010",
        codigo_iae_epigrafe=None,
        nombre="Pago a proveedor",
        descripcion=(
            "Pago de una factura recibida. Debe: cuenta 400 (proveedores, "
            "abono de deuda). Haber: cuenta 570 (bancos/caja)."
        ),
        cuentas_debe=("400",),
        cuentas_haber=("570",),
        campos_requeridos=(
            "importe",
            "fecha_pago",
            "numero_factura",
            "proveedor_id",
            "medio_pago",
        ),
        requiere_documentacion=False,
        cuenta_especial_nota=None,
    ),
}


def obtener_arquetipo_ganaderia(arquetipo_id: str) -> Optional[ArquetipoSectorial]:
    """Obtiene un arquetipo de ganadería por su ID."""
    return ARQUETIPOS_GANADERIA.get(arquetipo_id)


def listar_arquetipos_ganaderia() -> tuple[ArquetipoSectorial, ...]:
    """Lista todos los arquetipos de ganadería."""
    return tuple(ARQUETIPOS_GANADERIA.values())


def verificar_cuadratura_arquetipo_ganaderia(arq: ArquetipoSectorial) -> bool:
    """Verifica que el arquetipo tenga doble entrada cuadrada."""
    return bool(arq.cuentas_debe) and bool(arq.cuentas_haber)
