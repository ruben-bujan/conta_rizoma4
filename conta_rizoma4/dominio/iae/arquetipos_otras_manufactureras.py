# -*- coding: utf-8 -*-
"""
Arquetipos sectoriales de Otras industrias manufactureras
(IAE División 4, Sección 1ª).
==========================================================

Arquetipos contables para otras industrias manufactureras que generan
asientos sobre cuentas PGC ya existentes en la suite, sin crear cuentas
nuevas.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Optional

from .estructura_iae import ArquetipoSectorial


# =============================================================================
# Registro de arquetipos sectoriales de Otras manufactureras
# =============================================================================

ARQUETIPOS_OTRAS_MANUFACTURAS: dict[str, ArquetipoSectorial] = {
    # -----------------------------------------------------------------------
    # ARC-OTRAS-VENTA — Venta de productos manufacturados (ingreso)
    # -----------------------------------------------------------------------
    "ARC-OTRAS-VENTA": ArquetipoSectorial(
        arquetipo_id="ARC-OTRAS-VENTA",
        subdominio_codigo="4",
        codigo_iae_grupo="410",
        codigo_iae_epigrafe=None,
        nombre="Venta de productos manufacturados",
        descripcion=(
            "Venta de productos de otras industrias manufactureras. Debe: "
            "cuenta 430 (clientes). Haber: cuenta 700 (ventas de productos) "
            "+ 4721 (IVA repercutido)."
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
    # ARC-OTRAS-COMPRA — Compra de materias primas (gasto)
    # -----------------------------------------------------------------------
    "ARC-OTRAS-COMPRA": ArquetipoSectorial(
        arquetipo_id="ARC-OTRAS-COMPRA",
        subdominio_codigo="4",
        codigo_iae_grupo="410",
        codigo_iae_epigrafe=None,
        nombre="Compra de materias primas para fabricación",
        descripcion=(
            "Compra de materias primas, componentes y suministros para la "
            "fabricación. Debe: cuenta 600 (compras) + 4720 (IVA soportado). "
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
    # ARC-OTRAS-COBRACLIENTE — Cobro a cliente (tesorería)
    # -----------------------------------------------------------------------
    "ARC-OTRAS-COBRACLIENTE": ArquetipoSectorial(
        arquetipo_id="ARC-OTRAS-COBRACLIENTE",
        subdominio_codigo="4",
        codigo_iae_grupo="410",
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
    # ARC-OTRAS-PAGOPROVEEDOR — Pago a proveedor (tesorería)
    # -----------------------------------------------------------------------
    "ARC-OTRAS-PAGOPROVEEDOR": ArquetipoSectorial(
        arquetipo_id="ARC-OTRAS-PAGOPROVEEDOR",
        subdominio_codigo="4",
        codigo_iae_grupo="410",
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


def obtener_arquetipo_otras_manufactureras(arquetipo_id: str) -> Optional[ArquetipoSectorial]:
    """Obtiene un arquetipo de otras manufactureras por su ID."""
    return ARQUETIPOS_OTRAS_MANUFACTURAS.get(arquetipo_id)


def listar_arquetipos_otras_manufactureras() -> tuple[ArquetipoSectorial, ...]:
    """Lista todos los arquetipos de otras manufactureras."""
    return tuple(ARQUETIPOS_OTRAS_MANUFACTURAS.values())


def verificar_cuadratura_arquetipo_otras_manufactureras(arq: ArquetipoSectorial) -> bool:
    """Verifica que el arquetipo tenga doble entrada cuadrada."""
    return bool(arq.cuentas_debe) and bool(arq.cuentas_haber)
