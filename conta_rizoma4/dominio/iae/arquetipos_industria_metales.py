# -*- coding: utf-8 -*-
"""
Arquetipos sectoriales de Industrias transformadoras de metales / mecánica
de precisión (IAE División 3, Sección 1ª).
=============================================================================

Arquetipos contables para industrias metalúrgicas y mecánica de precisión
que generan asientos sobre cuentas PGC ya existentes en la suite, sin crear
cuentas nuevas.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Optional

from .estructura_iae import ArquetipoSectorial


# =============================================================================
# Registro de arquetipos sectoriales de Industrias de metales
# =============================================================================

ARQUETIPOS_INDUSTRIA_METALES: dict[str, ArquetipoSectorial] = {
    # -----------------------------------------------------------------------
    # ARC-IND-METALES-VENTA — Venta de productos metálicos (ingreso)
    # -----------------------------------------------------------------------
    "ARC-IND-METALES-VENTA": ArquetipoSectorial(
        arquetipo_id="ARC-IND-METALES-VENTA",
        subdominio_codigo="3",
        codigo_iae_grupo="310",
        codigo_iae_epigrafe=None,
        nombre="Venta de productos metálicos y mecánica de precisión",
        descripcion=(
            "Venta de productos de transformación de metales y piezas de "
            "mecánica de precisión. Debe: cuenta 430 (clientes). Haber: "
            "cuenta 700 (ventas de productos) + 4721 (IVA repercutido)."
        ),
        cuentas_debe=("430",),
        cuentas_haber=("700", "4721"),
        campos_requeridos=(
            "importe_base",
            "tipo_iva",
            "fecha_venta",
            "numero_factura",
            "cliente_id",
            "producto_id",
        ),
        requiere_documentacion=True,
        cuenta_especial_nota=None,
    ),

    # -----------------------------------------------------------------------
    # ARC-IND-METALES-COMPRA — Compra de materias primas metálicas (gasto)
    # -----------------------------------------------------------------------
    "ARC-IND-METALES-COMPRA": ArquetipoSectorial(
        arquetipo_id="ARC-IND-METALES-COMPRA",
        subdominio_codigo="3",
        codigo_iae_grupo="310",
        codigo_iae_epigrafe=None,
        nombre="Compra de materias primas metálicas",
        descripcion=(
            "Compra de metales, aleaciones y materias primas para la industria "
            "metalúrgica. Debe: cuenta 600 (compras) + 4720 (IVA soportado). "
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
            "materia_prima_id",
        ),
        requiere_documentacion=True,
        cuenta_especial_nota=None,
    ),

    # -----------------------------------------------------------------------
    # ARC-IND-METALES-COBRACLIENTE — Cobro a cliente (tesorería)
    # -----------------------------------------------------------------------
    "ARC-IND-METALES-COBRACLIENTE": ArquetipoSectorial(
        arquetipo_id="ARC-IND-METALES-COBRACLIENTE",
        subdominio_codigo="3",
        codigo_iae_grupo="310",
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
    # ARC-IND-METALES-PAGOPROVEEDOR — Pago a proveedor (tesorería)
    # -----------------------------------------------------------------------
    "ARC-IND-METALES-PAGOPROVEEDOR": ArquetipoSectorial(
        arquetipo_id="ARC-IND-METALES-PAGOPROVEEDOR",
        subdominio_codigo="3",
        codigo_iae_grupo="310",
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


def obtener_arquetipo_industria_metales(arquetipo_id: str) -> Optional[ArquetipoSectorial]:
    """Obtiene un arquetipo de industrias de metales por su ID."""
    return ARQUETIPOS_INDUSTRIA_METALES.get(arquetipo_id)


def listar_arquetipos_industria_metales() -> tuple[ArquetipoSectorial, ...]:
    """Lista todos los arquetipos de industrias de metales."""
    return tuple(ARQUETIPOS_INDUSTRIA_METALES.values())


def verificar_cuadratura_arquetipo_industria_metales(arq: ArquetipoSectorial) -> bool:
    """Verifica que el arquetipo tenga doble entrada cuadrada."""
    return bool(arq.cuentas_debe) and bool(arq.cuentas_haber)
