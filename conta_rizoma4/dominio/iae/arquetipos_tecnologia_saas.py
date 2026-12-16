# -*- coding: utf-8 -*-
"""
Arquetipos sectoriales de Tecnología SaaS (software como servicio, licencias, cloud).
=====================================================================================

Arquetipos contables para el dominio de tecnología SaaS que generan asientos sobre
cuentas PGC ya existentes en la suite, sin crear cuentas nuevas.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Optional

from .estructura_iae import ArquetipoSectorial


# =============================================================================
# Registro de arquetipos sectoriales de Tecnología SaaS
# =============================================================================

ARQUETIPOS_TECNOLOGIA_SAAS: dict[str, ArquetipoSectorial] = {
    # -----------------------------------------------------------------------
    # ARC-SAA-SUSCRIPCION — Suscripción SaaS / licencias de software
    # -----------------------------------------------------------------------
    "ARC-SAA-SUSCRIPCION": ArquetipoSectorial(
        arquetipo_id="ARC-SAA-SUSCRIPCION",
        subdominio_codigo="T",
        codigo_iae_grupo=None,
        codigo_iae_epigrafe=None,
        nombre="Suscripción SaaS / licencia de software",
        descripcion=(
            "Ingreso por suscripción a software como servicio (SaaS) o "
            "licencias de software. Debe: cuenta 430 (clientes). Haber: "
            "cuenta 700 (prestación de servicios) + 4721 (IVA repercutido)."
        ),
        cuentas_debe=("430",),
        cuentas_haber=("700", "4721"),
        campos_requeridos=(
            "importe_base",
            "tipo_iva",
            "fecha_suscripcion",
            "numero_factura",
            "cliente_id",
        ),
        requiere_documentacion=True,
        cuenta_especial_nota=None,
    ),

    # -----------------------------------------------------------------------
    # ARC-SAA-CLOUD — Servicios cloud / infraestructura tecnológica
    # -----------------------------------------------------------------------
    "ARC-SAA-CLOUD": ArquetipoSectorial(
        arquetipo_id="ARC-SAA-CLOUD",
        subdominio_codigo="T",
        codigo_iae_grupo=None,
        codigo_iae_epigrafe=None,
        nombre="Servicios cloud e infraestructura tecnológica",
        descripcion=(
            "Servicios de computación en la nube (IaaS, PaaS, hosting, "
            "almacenamiento cloud). Debe: cuenta 430 (clientes). Haber: "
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
    # ARC-SAA-GASTO — Gastos tecnológicos (software, hardware, mantenimiento TI)
    # -----------------------------------------------------------------------
    "ARC-SAA-GASTO": ArquetipoSectorial(
        arquetipo_id="ARC-SAA-GASTO",
        subdominio_codigo="T",
        codigo_iae_grupo=None,
        codigo_iae_epigrafe=None,
        nombre="Gastos tecnológicos y software",
        descripcion=(
            "Gastos derivados de la actividad tecnológica (compra de software, "
            "hardware, mantenimiento TI, licencias). Debe: cuenta 623 "
            "(reparaciones y conservación) o 629 (otros servicios de gestión) "
            "+ 4720 (IVA soportado). Haber: cuenta 400 (proveedores)."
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


def obtener_arquetipo_tecnologia_saas(arquetipo_id: str) -> Optional[ArquetipoSectorial]:
    """Obtiene un arquetipo de tecnología SaaS por su ID."""
    return ARQUETIPOS_TECNOLOGIA_SAAS.get(arquetipo_id)


def listar_arquetipos_tecnologia_saas() -> tuple[ArquetipoSectorial, ...]:
    """Lista todos los arquetipos de tecnología SaaS."""
    return tuple(ARQUETIPOS_TECNOLOGIA_SAAS.values())


def verificar_cuadratura_arquetipo_tecnologia_saas(arq: ArquetipoSectorial) -> bool:
    """Verifica que el arquetipo tenga doble entrada cuadrada."""
    return bool(arq.cuentas_debe) and bool(arq.cuentas_haber)
