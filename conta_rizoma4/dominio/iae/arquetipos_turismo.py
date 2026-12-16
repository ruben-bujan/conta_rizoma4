# -*- coding: utf-8 -*-
"""
Arquetipos sectoriales de Turismo (agencias de viajes, operadores turísticos, guías).
=====================================================================================

Arquetipos contables para el dominio de turismo que generan asientos sobre
cuentas PGC ya existentes en la suite, sin crear cuentas nuevas.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Optional

from .estructura_iae import ArquetipoSectorial


# =============================================================================
# Registro de arquetipos sectoriales de Turismo
# =============================================================================

ARQUETIPOS_TURISMO: dict[str, ArquetipoSectorial] = {
    # -----------------------------------------------------------------------
    # ARC-TUR-PAQUETE — Paquete turístico / viaje organizado
    # -----------------------------------------------------------------------
    "ARC-TUR-PAQUETE": ArquetipoSectorial(
        arquetipo_id="ARC-TUR-PAQUETE",
        subdominio_codigo="W",
        codigo_iae_grupo=None,
        codigo_iae_epigrafe=None,
        nombre="Paquete turístico / viaje organizado",
        descripcion=(
            "Venta de paquetes turísticos y viajes organizados. Debe: cuenta "
            "430 (clientes/turistas). Haber: cuenta 700 (prestación de "
            "servicios) + 4721 (IVA repercutido)."
        ),
        cuentas_debe=("430",),
        cuentas_haber=("700", "4721"),
        campos_requeridos=(
            "importe_base",
            "tipo_iva",
            "fecha_viaje",
            "numero_factura",
            "cliente_id",
        ),
        requiere_documentacion=True,
        cuenta_especial_nota=None,
    ),

    # -----------------------------------------------------------------------
    # ARC-TUR-ALOJAMIENTO — Alojamiento turístico (hoteles, apartamentos)
    # -----------------------------------------------------------------------
    "ARC-TUR-ALOJAMIENTO": ArquetipoSectorial(
        arquetipo_id="ARC-TUR-ALOJAMIENTO",
        subdominio_codigo="W",
        codigo_iae_grupo=None,
        codigo_iae_epigrafe=None,
        nombre="Alojamiento turístico",
        descripcion=(
            "Prestación de servicios de alojamiento turístico (hoteles, "
            "apartamentos turísticos, campings). Debe: cuenta 430 "
            "(clientes/huéspedes). Haber: cuenta 700 (prestación de servicios) "
            "+ 4721 (IVA repercutido)."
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
    # ARC-TUR-GASTO — Gastos de agencia de viajes (transporte, comisiones)
    # -----------------------------------------------------------------------
    "ARC-TUR-GASTO": ArquetipoSectorial(
        arquetipo_id="ARC-TUR-GASTO",
        subdominio_codigo="W",
        codigo_iae_grupo=None,
        codigo_iae_epigrafe=None,
        nombre="Gastos de agencia de viajes",
        descripcion=(
            "Gastos derivados de la actividad de agencia de viajes "
            "(transporte, comisiones, suministros de oficina). Debe: cuenta "
            "622 (otros gastos de gestión) + 4720 (IVA soportado). Haber: "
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
}


def obtener_arquetipo_turismo(arquetipo_id: str) -> Optional[ArquetipoSectorial]:
    """Obtiene un arquetipo de turismo por su ID."""
    return ARQUETIPOS_TURISMO.get(arquetipo_id)


def listar_arquetipos_turismo() -> tuple[ArquetipoSectorial, ...]:
    """Lista todos los arquetipos de turismo."""
    return tuple(ARQUETIPOS_TURISMO.values())


def verificar_cuadratura_arquetipo_turismo(arq: ArquetipoSectorial) -> bool:
    """Verifica que el arquetipo tenga doble entrada cuadrada."""
    return bool(arq.cuentas_debe) and bool(arq.cuentas_haber)
