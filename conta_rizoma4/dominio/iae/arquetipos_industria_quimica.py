# -*- coding: utf-8 -*-
"""
Arquetipos sectoriales de Industria química y minerales no energéticos
(IAE División 2, Sección 1ª).
=======================================================================

Arquetipos contables para la industria química y extracción de minerales
no energéticos que generan asientos sobre cuentas PGC ya existentes en la
suite, sin crear cuentas nuevas.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Optional

from .estructura_iae import ArquetipoSectorial


# =============================================================================
# Registro de arquetipos sectoriales de Industria química
# =============================================================================

ARQUETIPOS_INDUSTRIA_QUIMICA: dict[str, ArquetipoSectorial] = {
    # -----------------------------------------------------------------------
    # ARC-IND-QUIMICA-VENTA — Venta de productos químicos (ingreso)
    # -----------------------------------------------------------------------
    "ARC-IND-QUIMICA-VENTA": ArquetipoSectorial(
        arquetipo_id="ARC-IND-QUIMICA-VENTA",
        subdominio_codigo="2",
        codigo_iae_grupo="210",
        codigo_iae_epigrafe=None,
        nombre="Venta de productos químicos y minerales",
        descripcion=(
            "Venta de productos de la industria química y minerales no "
            "energéticos. Debe: cuenta 430 (clientes). Haber: cuenta 700 "
            "(ventas de mercaderías/productos) + 4721 (IVA repercutido)."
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
    # ARC-IND-QUIMICA-COMPRA — Compra de materias primas (gasto)
    # -----------------------------------------------------------------------
    "ARC-IND-QUIMICA-COMPRA": ArquetipoSectorial(
        arquetipo_id="ARC-IND-QUIMICA-COMPRA",
        subdominio_codigo="2",
        codigo_iae_grupo="210",
        codigo_iae_epigrafe=None,
        nombre="Compra de materias primas y suministros químicos",
        descripcion=(
            "Compra de materias primas, reactivos y suministros para la "
            "industria química. Debe: cuenta 600 (compras) + 4720 (IVA "
            "soportado). Haber: cuenta 400 (proveedores)."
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
    # ARC-IND-QUIMICA-COBRACLIENTE — Cobro a cliente (tesorería)
    # -----------------------------------------------------------------------
    "ARC-IND-QUIMICA-COBRACLIENTE": ArquetipoSectorial(
        arquetipo_id="ARC-IND-QUIMICA-COBRACLIENTE",
        subdominio_codigo="2",
        codigo_iae_grupo="210",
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
    # ARC-IND-QUIMICA-PAGOPROVEEDOR — Pago a proveedor (tesorería)
    # -----------------------------------------------------------------------
    "ARC-IND-QUIMICA-PAGOPROVEEDOR": ArquetipoSectorial(
        arquetipo_id="ARC-IND-QUIMICA-PAGOPROVEEDOR",
        subdominio_codigo="2",
        codigo_iae_grupo="210",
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


def obtener_arquetipo_industria_quimica(arquetipo_id: str) -> Optional[ArquetipoSectorial]:
    """Obtiene un arquetipo de industria química por su ID."""
    return ARQUETIPOS_INDUSTRIA_QUIMICA.get(arquetipo_id)


def listar_arquetipos_industria_quimica() -> tuple[ArquetipoSectorial, ...]:
    """Lista todos los arquetipos de industria química."""
    return tuple(ARQUETIPOS_INDUSTRIA_QUIMICA.values())


def verificar_cuadratura_arquetipo_industria_quimica(arq: ArquetipoSectorial) -> bool:
    """Verifica que el arquetipo tenga doble entrada cuadrada."""
    return bool(arq.cuentas_debe) and bool(arq.cuentas_haber)
