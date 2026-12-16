# -*- coding: utf-8 -*-
"""
Arquetipos sectoriales de Agricultura (sector primario / cosechas / PAC).
==============================================================================

Arquetipos contables para el dominio de agricultura que generan asientos sobre
cuentas PGC ya existentes en la suite, sin crear cuentas nuevas.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Optional

from .estructura_iae import ArquetipoSectorial


# =============================================================================
# Registro de arquetipos sectoriales de Agricultura
# =============================================================================

ARQUETIPOS_AGRICULTURA: dict[str, ArquetipoSectorial] = {
    # -----------------------------------------------------------------------
    # ARC-AGR-SERVICIO — Servicios agrícolas (laboreo, cosecha, tratamientos)
    # -----------------------------------------------------------------------
    "ARC-AGR-SERVICIO": ArquetipoSectorial(
        arquetipo_id="ARC-AGR-SERVICIO",
        subdominio_codigo="A",
        codigo_iae_grupo=None,
        codigo_iae_epigrafe=None,
        nombre="Servicios agrícolas",
        descripcion=(
            "Prestación de servicios agrícolas (laboreo, cosecha, tratamientos "
            "fitosanitarios). Debe: cuenta 430 (clientes). "
            "Haber: cuenta 700 (prestación de servicios) + 4721 (IVA repercutido)."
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
    # ARC-AGR-GASTO — Gastos de producción agrícola (semillas, fertilizantes,
    #                 fitosanitarios, combustible maquinaria)
    # -----------------------------------------------------------------------
    "ARC-AGR-GASTO": ArquetipoSectorial(
        arquetipo_id="ARC-AGR-GASTO",
        subdominio_codigo="A",
        codigo_iae_grupo=None,
        codigo_iae_epigrafe=None,
        nombre="Gastos de producción agrícola",
        descripcion=(
            "Gastos derivados de la actividad agrícola (compra de semillas, "
            "fertilizantes, fitosanitarios, combustible). Debe: cuenta 600 "
            "(compra de mercaderías) + 4720 (IVA soportado). "
            "Haber: cuenta 400 (proveedores)."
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

    # -----------------------------------------------------------------------
    # ARC-AGR-SUBVENCION — Subvenciones públicas (PAC y ayudas agrarias)
    # -----------------------------------------------------------------------
    "ARC-AGR-SUBVENCION": ArquetipoSectorial(
        arquetipo_id="ARC-AGR-SUBVENCION",
        subdominio_codigo="A",
        codigo_iae_grupo=None,
        codigo_iae_epigrafe=None,
        nombre="Subvención pública agrícola (PAC)",
        descripcion=(
            "Ingreso por subvención o ayuda pública (PAC) para actividad "
            "agrícola. Debe: cuenta 430 (organismo concedente) o 570 "
            "(bancos, si ya ingresado). Haber: cuenta 740 (subvenciones)."
        ),
        cuentas_debe=("430",),
        cuentas_haber=("740",),
        campos_requeridos=(
            "importe",
            "fecha_concesion",
            "numero_expediente",
            "organo_concedente",
        ),
        requiere_documentacion=True,
        cuenta_especial_nota=None,
    ),
}


def obtener_arquetipo_agricultura(arquetipo_id: str) -> Optional[ArquetipoSectorial]:
    """Obtiene un arquetipo de agricultura por su ID."""
    return ARQUETIPOS_AGRICULTURA.get(arquetipo_id)


def listar_arquetipos_agricultura() -> tuple[ArquetipoSectorial, ...]:
    """Lista todos los arquetipos de agricultura."""
    return tuple(ARQUETIPOS_AGRICULTURA.values())


def verificar_cuadratura_arquetipo_agricultura(arq: ArquetipoSectorial) -> bool:
    """Verifica que el arquetipo tenga doble entrada cuadrada."""
    return bool(arq.cuentas_debe) and bool(arq.cuentas_haber)
