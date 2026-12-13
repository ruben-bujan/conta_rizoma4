# -*- coding: utf-8 -*-
"""
Arquetipos sectoriales de Jurídico (servicios legales).
========================================================

Arquetipos contables para el dominio jurídico (abogacía, servicios legales) que
generan asientos sobre cuentas PGC ya existentes en la suite, sin crear cuentas
nuevas.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Optional

from .estructura_iae import ArquetipoSectorial


# =============================================================================
# Registro de arquetipos sectoriales de Jurídico
# =============================================================================

ARQUETIPOS_JURIDICO: dict[str, ArquetipoSectorial] = {
    # -----------------------------------------------------------------------
    # ARC-JUR-SERVICIO — Servicios jurídicos y honorarios profesionales
    # -----------------------------------------------------------------------
    "ARC-JUR-SERVICIO": ArquetipoSectorial(
        arquetipo_id="ARC-JUR-SERVICIO",
        subdominio_codigo="J",
        codigo_iae_grupo=None,
        codigo_iae_epigrafe=None,
        nombre="Servicios jurídicos y honorarios profesionales",
        descripcion=(
            "Prestación de servicios jurídicos, asesoría legal o honorarios de "
            "abogacía. Debe: cuenta 430 (clientes). "
            "Haber: cuenta 700 (prestación de servicios profesionales) + "
            "4721 (IVA repercutido)."
        ),
        cuentas_debe=("430",),
        cuentas_haber=("700", "4721"),
        campos_requeridos=(
            "importe_base",
            "tipo_iva",
            "fecha_servicio",
            "numero_factura",
            "cliente_id",
            "expediente_id",
        ),
        requiere_documentacion=True,
        cuenta_especial_nota=None,
    ),

    # -----------------------------------------------------------------------
    # ARC-JUR-GASTO — Gastos jurídicos (procurador, notario, tasas)
    # -----------------------------------------------------------------------
    "ARC-JUR-GASTO": ArquetipoSectorial(
        arquetipo_id="ARC-JUR-GASTO",
        subdominio_codigo="J",
        codigo_iae_grupo=None,
        codigo_iae_epigrafe=None,
        nombre="Gastos jurídicos y costas procesales",
        descripcion=(
            "Gastos derivados de la actividad jurídica (procurador, notario, "
            "tasas judiciales, informes periciales). Debe: cuenta 622 (otros "
            "gastos de gestión) + 4720 (IVA soportado). Haber: cuenta 400 "
            "(proveedores)."
        ),
        cuentas_debe=("622", "4720"),
        cuentas_haber=("400",),
        campos_requeridos=(
            "importe_base",
            "tipo_iva",
            "fecha_gasto",
            "numero_factura",
            "proveedor_id",
            "expediente_id",
        ),
        requiere_documentacion=True,
        cuenta_especial_nota=None,
    ),
}


def obtener_arquetipo_juridico(arquetipo_id: str) -> Optional[ArquetipoSectorial]:
    """Obtiene un arquetipo jurídico por su ID."""
    return ARQUETIPOS_JURIDICO.get(arquetipo_id)


def listar_arquetipos_juridico() -> tuple[ArquetipoSectorial, ...]:
    """Lista todos los arquetipos jurídicos."""
    return tuple(ARQUETIPOS_JURIDICO.values())


def verificar_cuadratura_arquetipo_juridico(arq: ArquetipoSectorial) -> bool:
    """Verifica que el arquetipo tenga doble entrada cuadrada."""
    return bool(arq.cuentas_debe) and bool(arq.cuentas_haber)
