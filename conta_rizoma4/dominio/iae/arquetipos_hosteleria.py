# -*- coding: utf-8 -*-
"""
Arquetipos sectoriales de Hostelería (restaurantes, hoteles, catering).
========================================================================

Arquetipos contables para el dominio de hostelería que generan asientos sobre
cuentas PGC ya existentes en la suite, sin crear cuentas nuevas.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Optional

from .estructura_iae import ArquetipoSectorial


# =============================================================================
# Registro de arquetipos sectoriales de Hostelería
# =============================================================================

ARQUETIPOS_HOSTELERIA: dict[str, ArquetipoSectorial] = {
    # -----------------------------------------------------------------------
    # ARC-HOS-ALOJAMIENTO — Alojamiento hotelero
    # -----------------------------------------------------------------------
    "ARC-HOS-ALOJAMIENTO": ArquetipoSectorial(
        arquetipo_id="ARC-HOS-ALOJAMIENTO",
        subdominio_codigo="H",
        codigo_iae_grupo=None,
        codigo_iae_epigrafe=None,
        nombre="Alojamiento hotelero",
        descripcion=(
            "Prestación de servicios de alojamiento (hoteles, pensiones, "
            "apartamentos turísticos). Debe: cuenta 430 (clientes/huéspedes). "
            "Haber: cuenta 700 (prestación de servicios) + 4721 (IVA "
            "repercutido)."
        ),
        cuentas_debe=("430",),
        cuentas_haber=("700", "4721"),
        campos_requeridos=(
            "importe_base",
            "tipo_iva",
            "fecha_estancia",
            "numero_factura",
            "cliente_id",
        ),
        requiere_documentacion=True,
        cuenta_especial_nota=None,
    ),

    # -----------------------------------------------------------------------
    # ARC-HOS-RESTAURACION — Restauración y catering
    # -----------------------------------------------------------------------
    "ARC-HOS-RESTAURACION": ArquetipoSectorial(
        arquetipo_id="ARC-HOS-RESTAURACION",
        subdominio_codigo="H",
        codigo_iae_grupo=None,
        codigo_iae_epigrafe=None,
        nombre="Restauración y catering",
        descripcion=(
            "Prestación de servicios de restauración (restaurantes, bares, "
            "catering). Debe: cuenta 430 (clientes/comensales). Haber: "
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
    # ARC-HOS-GASTO — Gastos de hostelería (alimentos, bebidas, suministros)
    # -----------------------------------------------------------------------
    "ARC-HOS-GASTO": ArquetipoSectorial(
        arquetipo_id="ARC-HOS-GASTO",
        subdominio_codigo="H",
        codigo_iae_grupo=None,
        codigo_iae_epigrafe=None,
        nombre="Gastos de hostelería",
        descripcion=(
            "Gastos derivados de la actividad hostelera (compra de alimentos, "
            "bebidas, suministros, energía). Debe: cuenta 600 (compra de "
            "mercaderías) + 4720 (IVA soportado). Haber: cuenta 400 "
            "(proveedores)."
        ),
        cuentas_debe=("600", "4720"),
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


def obtener_arquetipo_hosteleria(arquetipo_id: str) -> Optional[ArquetipoSectorial]:
    """Obtiene un arquetipo de hostelería por su ID."""
    return ARQUETIPOS_HOSTELERIA.get(arquetipo_id)


def listar_arquetipos_hosteleria() -> tuple[ArquetipoSectorial, ...]:
    """Lista todos los arquetipos de hostelería."""
    return tuple(ARQUETIPOS_HOSTELERIA.values())


def verificar_cuadratura_arquetipo_hosteleria(arq: ArquetipoSectorial) -> bool:
    """Verifica que el arquetipo tenga doble entrada cuadrada."""
    return bool(arq.cuentas_debe) and bool(arq.cuentas_haber)
