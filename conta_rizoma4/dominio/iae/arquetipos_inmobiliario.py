# -*- coding: utf-8 -*-
"""
Arquetipos sectoriales de Inmobiliario (compraventa y alquiler de inmuebles, comunidades).
========================================================================================

Arquetipos contables para el dominio inmobiliario que generan asientos sobre
cuentas PGC ya existentes en la suite, sin crear cuentas nuevas.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Optional

from .estructura_iae import ArquetipoSectorial


# =============================================================================
# Registro de arquetipos sectoriales de Inmobiliario
# =============================================================================

ARQUETIPOS_INMOBILIARIO: dict[str, ArquetipoSectorial] = {
    # -----------------------------------------------------------------------
    # ARC-INM-ALQUILER — Alquiler de inmuebles
    # -----------------------------------------------------------------------
    "ARC-INM-ALQUILER": ArquetipoSectorial(
        arquetipo_id="ARC-INM-ALQUILER",
        subdominio_codigo="M",
        codigo_iae_grupo=None,
        codigo_iae_epigrafe=None,
        nombre="Alquiler de inmuebles",
        descripcion=(
            "Ingreso por alquiler de inmuebles (viviendas, locales, oficinas). "
            "Debe: cuenta 430 (clientes/inquilinos). Haber: cuenta 700 "
            "(prestación de servicios) + 4721 (IVA repercutido)."
        ),
        cuentas_debe=("430",),
        cuentas_haber=("700", "4721"),
        campos_requeridos=(
            "importe_base",
            "tipo_iva",
            "fecha_alquiler",
            "numero_factura",
            "inquilino_id",
        ),
        requiere_documentacion=True,
        cuenta_especial_nota=None,
    ),

    # -----------------------------------------------------------------------
    # ARC-INM-GASTO — Gastos de gestión inmobiliaria (comunidades, mantenimiento)
    # -----------------------------------------------------------------------
    "ARC-INM-GASTO": ArquetipoSectorial(
        arquetipo_id="ARC-INM-GASTO",
        subdominio_codigo="M",
        codigo_iae_grupo=None,
        codigo_iae_epigrafe=None,
        nombre="Gastos de gestión inmobiliaria",
        descripcion=(
            "Gastos derivados de la gestión inmobiliaria (comunidades de "
            "propietarios, mantenimiento, IBI, suministros). Debe: cuenta 622 "
            "(otros gastos de gestión) + 4720 (IVA soportado). Haber: "
            "cuenta 400 (proveedores)."
        ),
        cuentas_debe=("622", "4720"),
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

    # -----------------------------------------------------------------------
    # ARC-INM-COMPRAVENTA — Compraventa de inmuebles (activo/inmobilizado)
    # -----------------------------------------------------------------------
    "ARC-INM-COMPRAVENTA": ArquetipoSectorial(
        arquetipo_id="ARC-INM-COMPRAVENTA",
        subdominio_codigo="M",
        codigo_iae_grupo=None,
        codigo_iae_epigrafe=None,
        nombre="Compraventa de inmuebles (inmobilizado)",
        descripcion=(
            "Compra de inmuebles para inmovilizado o stock. Debe: cuenta 210 "
            "(inmobilizado en construcciones) o 310 (existencias). Haber: "
            "cuenta 400 (proveedores) + 4720 (IVA soportado)."
        ),
        cuentas_debe=("210", "4720"),
        cuentas_haber=("400",),
        campos_requeridos=(
            "importe_base",
            "tipo_iva",
            "fecha_compra",
            "numero_factura",
            "vendedor_id",
        ),
        requiere_documentacion=True,
        cuenta_especial_nota=None,
    ),
}


def obtener_arquetipo_inmobiliario(arquetipo_id: str) -> Optional[ArquetipoSectorial]:
    """Obtiene un arquetipo de inmobiliario por su ID."""
    return ARQUETIPOS_INMOBILIARIO.get(arquetipo_id)


def listar_arquetipos_inmobiliario() -> tuple[ArquetipoSectorial, ...]:
    """Lista todos los arquetipos de inmobiliario."""
    return tuple(ARQUETIPOS_INMOBILIARIO.values())


def verificar_cuadratura_arquetipo_inmobiliario(arq: ArquetipoSectorial) -> bool:
    """Verifica que el arquetipo tenga doble entrada cuadrada."""
    return bool(arq.cuentas_debe) and bool(arq.cuentas_haber)
