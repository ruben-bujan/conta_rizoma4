# -*- coding: utf-8 -*-
"""
Arquetipos sectoriales de Logística (almacenamiento, distribución, logística integral).
======================================================================================

Arquetipos contables para el dominio de logística que generan asientos sobre
cuentas PGC ya existentes en la suite, sin crear cuentas nuevas.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Optional

from .estructura_iae import ArquetipoSectorial


# =============================================================================
# Registro de arquetipos sectoriales de Logística
# =============================================================================

ARQUETIPOS_LOGISTICA: dict[str, ArquetipoSectorial] = {
    # -----------------------------------------------------------------------
    # ARC-LOG-ALMACEN — Almacenamiento y custodia de mercancías
    # -----------------------------------------------------------------------
    "ARC-LOG-ALMACEN": ArquetipoSectorial(
        arquetipo_id="ARC-LOG-ALMACEN",
        subdominio_codigo="G",
        codigo_iae_grupo=None,
        codigo_iae_epigrafe=None,
        nombre="Almacenamiento y custodia de mercancías",
        descripcion=(
            "Servicios de almacenamiento y logística (almacenes, centros de "
            "distribución, cross-docking). Debe: cuenta 430 (clientes). "
            "Haber: cuenta 700 (prestación de servicios) + 4721 (IVA "
            "repercutido)."
        ),
        cuentas_debe=("430",),
        cuentas_haber=("700", "4721"),
        campos_requeridos=(
            "importe_base",
            "tipo_iva",
            "fecha_servicio",
            "numero_factura",
            "cliente_id",
        ),
        requiere_documentacion=True,
        cuenta_especial_nota=None,
    ),

    # -----------------------------------------------------------------------
    # ARC-LOG-TRANSPORTE — Transporte y distribución de mercancías
    # -----------------------------------------------------------------------
    "ARC-LOG-TRANSPORTE": ArquetipoSectorial(
        arquetipo_id="ARC-LOG-TRANSPORTE",
        subdominio_codigo="G",
        codigo_iae_grupo=None,
        codigo_iae_epigrafe=None,
        nombre="Transporte y distribución de mercancías",
        descripcion=(
            "Servicios de transporte de mercancías y distribución (campaña, "
            "última milla, grupaje). Debe: cuenta 430 (clientes). Haber: "
            "cuenta 700 (prestación de servicios) + 4721 (IVA repercutido)."
        ),
        cuentas_debe=("430",),
        cuentas_haber=("700", "4721"),
        campos_requeridos=(
            "importe_base",
            "tipo_iva",
            "fecha_servicio",
            "numero_factura",
            "cliente_id",
        ),
        requiere_documentacion=True,
        cuenta_especial_nota=None,
    ),

    # -----------------------------------------------------------------------
    # ARC-LOG-GASTO — Gastos de logística (combustible, peajes, mantenimiento)
    # -----------------------------------------------------------------------
    "ARC-LOG-GASTO": ArquetipoSectorial(
        arquetipo_id="ARC-LOG-GASTO",
        subdominio_codigo="G",
        codigo_iae_grupo=None,
        codigo_iae_epigrafe=None,
        nombre="Gastos de logística y transporte",
        descripcion=(
            "Gastos derivados de la actividad logística (combustible, peajes, "
            "mantenimiento de vehículos, alquiler de camiones). Debe: cuenta "
            "626 (gastos de transporte) + 4720 (IVA soportado). Haber: "
            "cuenta 400 (proveedores)."
        ),
        cuentas_debe=("626", "4720"),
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


def obtener_arquetipo_logistica(arquetipo_id: str) -> Optional[ArquetipoSectorial]:
    """Obtiene un arquetipo de logística por su ID."""
    return ARQUETIPOS_LOGISTICA.get(arquetipo_id)


def listar_arquetipos_logistica() -> tuple[ArquetipoSectorial, ...]:
    """Lista todos los arquetipos de logística."""
    return tuple(ARQUETIPOS_LOGISTICA.values())


def verificar_cuadratura_arquetipo_logistica(arq: ArquetipoSectorial) -> bool:
    """Verifica que el arquetipo tenga doble entrada cuadrada."""
    return bool(arq.cuentas_debe) and bool(arq.cuentas_haber)
