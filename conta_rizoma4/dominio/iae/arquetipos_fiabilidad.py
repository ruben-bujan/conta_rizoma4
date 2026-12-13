# -*- coding: utf-8 -*-
"""
Arquetipos sectoriales de Fiabilidad (postmortem de incidentes SRE).
=======================================================================

Arquetipos contables para el dominio de fiabilidad de sistemas (postmortem,
incidentes, SRE) que generan asientos sobre cuentas PGC ya existentes en la
suite, sin crear cuentas nuevas.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Optional

from .estructura_iae import ArquetipoSectorial


# =============================================================================
# Registro de arquetipos sectoriales de Fiabilidad
# =============================================================================

ARQUETIPOS_FIABILIDAD: dict[str, ArquetipoSectorial] = {
    # -----------------------------------------------------------------------
    # ARC-FIA-SERVICIO — Servicios de fiabilidad y auditoría de sistemas
    # -----------------------------------------------------------------------
    "ARC-FIA-SERVICIO": ArquetipoSectorial(
        arquetipo_id="ARC-FIA-SERVICIO",
        subdominio_codigo="F",
        codigo_iae_grupo=None,
        codigo_iae_epigrafe=None,
        nombre="Servicios de fiabilidad y postmortem",
        descripcion=(
            "Prestación de servicios de ingeniería de fiabilidad, análisis de "
            "postmortem o auditoría de sistemas. Debe: cuenta 430 (clientes). "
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
            "incidente_id",
        ),
        requiere_documentacion=True,
        cuenta_especial_nota=None,
    ),

    # -----------------------------------------------------------------------
    # ARC-FIA-GASTO — Gastos de herramientas y monitorización de fiabilidad
    # -----------------------------------------------------------------------
    "ARC-FIA-GASTO": ArquetipoSectorial(
        arquetipo_id="ARC-FIA-GASTO",
        subdominio_codigo="F",
        codigo_iae_grupo=None,
        codigo_iae_epigrafe=None,
        nombre="Gastos de herramientas de fiabilidad y monitorización",
        descripcion=(
            "Gastos en herramientas de monitorización, runbooks, licencias de "
            "observabilidad o servicios externos de SRE. Debe: cuenta 622 "
            "(otros gastos de gestión) + 4720 (IVA soportado). Haber: cuenta "
            "400 (proveedores)."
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


def obtener_arquetipo_fiabilidad(arquetipo_id: str) -> Optional[ArquetipoSectorial]:
    """Obtiene un arquetipo de fiabilidad por su ID."""
    return ARQUETIPOS_FIABILIDAD.get(arquetipo_id)


def listar_arquetipos_fiabilidad() -> tuple[ArquetipoSectorial, ...]:
    """Lista todos los arquetipos de fiabilidad."""
    return tuple(ARQUETIPOS_FIABILIDAD.values())


def verificar_cuadratura_arquetipo_fiabilidad(arq: ArquetipoSectorial) -> bool:
    """Verifica que el arquetipo tenga doble entrada cuadrada."""
    return bool(arq.cuentas_debe) and bool(arq.cuentas_haber)
