# -*- coding: utf-8 -*-
"""
Arquetipos sectoriales de Energía Renovable (parques eólicos, solares, autoconsumo).
====================================================================================

Arquetipos contables para el dominio de energía renovable que generan asientos
sobre cuentas PGC ya existentes en la suite, sin crear cuentas nuevas.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Optional

from .estructura_iae import ArquetipoSectorial


# =============================================================================
# Registro de arquetipos sectoriales de Energía Renovable
# =============================================================================

ARQUETIPOS_ENERGIA_RENOVABLE: dict[str, ArquetipoSectorial] = {
    # -----------------------------------------------------------------------
    # ARC-REN-ENERGIA — Venta de energía renovable (eólica, solar, autoconsumo)
    # -----------------------------------------------------------------------
    "ARC-REN-ENERGIA": ArquetipoSectorial(
        arquetipo_id="ARC-REN-ENERGIA",
        subdominio_codigo="R",
        codigo_iae_grupo=None,
        codigo_iae_epigrafe=None,
        nombre="Venta de energía renovable",
        descripcion=(
            "Ingreso por venta de energía renovable (eólica, solar, "
            "autoconsumo). Debe: cuenta 430 (clientes). Haber: cuenta 700 "
            "(prestación de servicios) + 4721 (IVA repercutido)."
        ),
        cuentas_debe=("430",),
        cuentas_haber=("700", "4721"),
        campos_requeridos=(
            "importe_base",
            "tipo_iva",
            "fecha_energia",
            "numero_factura",
            "cliente_id",
        ),
        requiere_documentacion=True,
        cuenta_especial_nota=None,
    ),

    # -----------------------------------------------------------------------
    # ARC-REN-INMOBILIZADO — Adquisición de instalaciones renovables
    # -----------------------------------------------------------------------
    "ARC-REN-INMOBILIZADO": ArquetipoSectorial(
        arquetipo_id="ARC-REN-INMOBILIZADO",
        subdominio_codigo="R",
        codigo_iae_grupo=None,
        codigo_iae_epigrafe=None,
        nombre="Adquisición de instalaciones renovables (inmobilizado)",
        descripcion=(
            "Compra de instalaciones de energía renovable (parques eólicos, "
            "placas solares). Debe: cuenta 212 (instalaciones técnicas). "
            "Haber: cuenta 400 (proveedores) + 4720 (IVA soportado)."
        ),
        cuentas_debe=("212", "4720"),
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
    # ARC-REN-MANTENIMIENTO — Mantenimiento de instalaciones renovables
    # -----------------------------------------------------------------------
    "ARC-REN-MANTENIMIENTO": ArquetipoSectorial(
        arquetipo_id="ARC-REN-MANTENIMIENTO",
        subdominio_codigo="R",
        codigo_iae_grupo=None,
        codigo_iae_epigrafe=None,
        nombre="Mantenimiento de instalaciones renovables",
        descripcion=(
            "Gastos de mantenimiento de instalaciones renovables. Debe: "
            "cuenta 623 (reparaciones y conservación) + 4720 (IVA soportado). "
            "Haber: cuenta 400 (proveedores)."
        ),
        cuentas_debe=("623", "4720"),
        cuentas_haber=("400",),
        campos_requeridos=(
            "importe_base",
            "tipo_iva",
            "fecha_gasto",
            "numero_factura",
            "proveedor_id",
        ),
        requiere_documentacion=True,
        cuenta_especial_nota=None,
    ),
}


def obtener_arquetipo_energia_renovable(arquetipo_id: str) -> Optional[ArquetipoSectorial]:
    """Obtiene un arquetipo de energía renovable por su ID."""
    return ARQUETIPOS_ENERGIA_RENOVABLE.get(arquetipo_id)


def listar_arquetipos_energia_renovable() -> tuple[ArquetipoSectorial, ...]:
    """Lista todos los arquetipos de energía renovable."""
    return tuple(ARQUETIPOS_ENERGIA_RENOVABLE.values())


def verificar_cuadratura_arquetipo_energia_renovable(arq: ArquetipoSectorial) -> bool:
    """Verifica que el arquetipo tenga doble entrada cuadrada."""
    return bool(arq.cuentas_debe) and bool(arq.cuentas_haber)
