# -*- coding: utf-8 -*-
"""
Arquetipos sectoriales de Ciencia (metaciencia / replicación).
=============================================================

Arquetipos contables para el dominio de investigación científica que generan
asientos sobre cuentas PGC ya existentes en la suite, sin crear cuentas nuevas.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Optional

from .estructura_iae import ArquetipoSectorial


# =============================================================================
# Registro de arquetipos sectoriales de Ciencia
# =============================================================================

ARQUETIPOS_CIENCIA: dict[str, ArquetipoSectorial] = {
    # -----------------------------------------------------------------------
    # ARC-CIE-SERVICIO — Servicios de investigación / consultoría científica
    # -----------------------------------------------------------------------
    "ARC-CIE-SERVICIO": ArquetipoSectorial(
        arquetipo_id="ARC-CIE-SERVICIO",
        subdominio_codigo="C",
        codigo_iae_grupo=None,
        codigo_iae_epigrafe=None,
        nombre="Servicios de investigación científica",
        descripcion=(
            "Prestación de servicios de investigación, metaciencia o "
            "consultoría científica. Debe: cuenta 430 (clientes). "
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
    # ARC-CIE-GASTO — Gastos de investigación y desarrollo
    # -----------------------------------------------------------------------
    "ARC-CIE-GASTO": ArquetipoSectorial(
        arquetipo_id="ARC-CIE-GASTO",
        subdominio_codigo="C",
        codigo_iae_grupo=None,
        codigo_iae_epigrafe=None,
        nombre="Gastos de investigación y materiales de laboratorio",
        descripcion=(
            "Gastos derivados de actividad investigadora (materiales, "
            "equipos, servicios externos). Debe: cuenta 622 (otros gastos de "
            "gestión) + 4720 (IVA soportado). Haber: cuenta 400 "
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
        ),
        requiere_documentacion=True,
        cuenta_especial_nota=None,
    ),

    # -----------------------------------------------------------------------
    # ARC-CIE-SUBVENCION — Subvenciones públicas recibidas (ingreso)
    # -----------------------------------------------------------------------
    "ARC-CIE-SUBVENCION": ArquetipoSectorial(
        arquetipo_id="ARC-CIE-SUBVENCION",
        subdominio_codigo="C",
        codigo_iae_grupo=None,
        codigo_iae_epigrafe=None,
        nombre="Subvención pública recibida",
        descripcion=(
            "Ingreso por subvención o ayuda pública para actividad "
            "investigadora. Debe: cuenta 430 (clientes/administraciones) o "
            "570 (bancos, si ya ingresado). Haber: cuenta 740 (subvenciones "
            "de capital o de explotación)."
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


def obtener_arquetipo_ciencia(arquetipo_id: str) -> Optional[ArquetipoSectorial]:
    """Obtiene un arquetipo de ciencia por su ID."""
    return ARQUETIPOS_CIENCIA.get(arquetipo_id)


def listar_arquetipos_ciencia() -> tuple[ArquetipoSectorial, ...]:
    """Lista todos los arquetipos de ciencia."""
    return tuple(ARQUETIPOS_CIENCIA.values())


def verificar_cuadratura_arquetipo_ciencia(arq: ArquetipoSectorial) -> bool:
    """Verifica que el arquetipo tenga doble entrada cuadrada."""
    return bool(arq.cuentas_debe) and bool(arq.cuentas_haber)
