# -*- coding: utf-8 -*-
"""
Arquetipos sectoriales de Consultoría (servicios empresariales, auditoría, asesoría).
=====================================================================================

Arquetipos contables para el dominio de consultoría que generan asientos sobre
cuentas PGC ya existentes en la suite, sin crear cuentas nuevas.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Optional

from .estructura_iae import ArquetipoSectorial


# =============================================================================
# Registro de arquetipos sectoriales de Consultoría
# =============================================================================

ARQUETIPOS_CONSULTORIA: dict[str, ArquetipoSectorial] = {
    # -----------------------------------------------------------------------
    # ARC-CON-ASESORIA — Servicios de asesoría y consultoría empresarial
    # -----------------------------------------------------------------------
    "ARC-CON-ASESORIA": ArquetipoSectorial(
        arquetipo_id="ARC-CON-ASESORIA",
        subdominio_codigo="V",
        codigo_iae_grupo=None,
        codigo_iae_epigrafe=None,
        nombre="Servicios de asesoría y consultoría",
        descripcion=(
            "Prestación de servicios de consultoría empresarial, auditoría o "
            "asesoría. Debe: cuenta 430 (clientes). Haber: cuenta 700 "
            "(prestación de servicios) + 4721 (IVA repercutido)."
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
    # ARC-CON-GASTO — Gastos de consultoría (desplazamientos, suministros,
    #                 formación, suscripciones profesionales)
    # -----------------------------------------------------------------------
    "ARC-CON-GASTO": ArquetipoSectorial(
        arquetipo_id="ARC-CON-GASTO",
        subdominio_codigo="V",
        codigo_iae_grupo=None,
        codigo_iae_epigrafe=None,
        nombre="Gastos de consultoría",
        descripcion=(
            "Gastos derivados de la actividad de consultoría (desplazamientos, "
            "formación, suscripciones profesionales, suministros de oficina). "
            "Debe: cuenta 622 (otros gastos de gestión) + 4720 (IVA "
            "soportado). Haber: cuenta 400 (proveedores)."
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


def obtener_arquetipo_consultoria(arquetipo_id: str) -> Optional[ArquetipoSectorial]:
    """Obtiene un arquetipo de consultoría por su ID."""
    return ARQUETIPOS_CONSULTORIA.get(arquetipo_id)


def listar_arquetipos_consultoria() -> tuple[ArquetipoSectorial, ...]:
    """Lista todos los arquetipos de consultoría."""
    return tuple(ARQUETIPOS_CONSULTORIA.values())


def verificar_cuadratura_arquetipo_consultoria(arq: ArquetipoSectorial) -> bool:
    """Verifica que el arquetipo tenga doble entrada cuadrada."""
    return bool(arq.cuentas_debe) and bool(arq.cuentas_haber)
