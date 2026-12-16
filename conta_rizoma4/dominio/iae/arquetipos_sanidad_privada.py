# -*- coding: utf-8 -*-
"""
Arquetipos sectoriales de Sanidad Privada (clínicas, hospitalización, servicios sanitarios no concertados).
=========================================================================================================

Arquetipos contables para el dominio de sanidad privada que generan asientos sobre
cuentas PGC ya existentes en la suite, sin crear cuentas nuevas.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Optional

from .estructura_iae import ArquetipoSectorial


# =============================================================================
# Registro de arquetipos sectoriales de Sanidad Privada
# =============================================================================

ARQUETIPOS_SANIDAD_PRIVADA: dict[str, ArquetipoSectorial] = {
    # -----------------------------------------------------------------------
    # ARC-SAN-HOSPITALIZACION — Hospitalización y servicios sanitarios
    # -----------------------------------------------------------------------
    "ARC-SAN-HOSPITALIZACION": ArquetipoSectorial(
        arquetipo_id="ARC-SAN-HOSPITALIZACION",
        subdominio_codigo="S",
        codigo_iae_grupo=None,
        codigo_iae_epigrafe=None,
        nombre="Hospitalización y servicios sanitarios",
        descripcion=(
            "Prestación de servicios sanitarios privados (hospitalización, "
            "consultas, intervenciones). Debe: cuenta 430 (clientes/pacientes). "
            "Haber: cuenta 700 (prestación de servicios) + 4721 (IVA repercutido)."
        ),
        cuentas_debe=("430",),
        cuentas_haber=("700", "4721"),
        campos_requeridos=(
            "importe_base",
            "tipo_iva",
            "fecha_servicio",
            "numero_factura",
            "paciente_id",
        ),
        requiere_documentacion=True,
        cuenta_especial_nota=None,
    ),

    # -----------------------------------------------------------------------
    # ARC-SAN-GASTO — Gastos de funcionamiento clínico
    # -----------------------------------------------------------------------
    "ARC-SAN-GASTO": ArquetipoSectorial(
        arquetipo_id="ARC-SAN-GASTO",
        subdominio_codigo="S",
        codigo_iae_grupo=None,
        codigo_iae_epigrafe=None,
        nombre="Gastos de clínica y material sanitario",
        descripcion=(
            "Gastos derivados de la actividad sanitaria (material médico, "
            "medicamentos, equipos, suministros). Debe: cuenta 600 (compra de "
            "mercaderías) + 4720 (IVA soportado). Haber: cuenta 400 (proveedores)."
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
    # ARC-SAN-SUBVENCION — Subvenciones sanitarias públicas
    # -----------------------------------------------------------------------
    "ARC-SAN-SUBVENCION": ArquetipoSectorial(
        arquetipo_id="ARC-SAN-SUBVENCION",
        subdominio_codigo="S",
        codigo_iae_grupo=None,
        codigo_iae_epigrafe=None,
        nombre="Subvención pública sanitaria",
        descripcion=(
            "Ingreso por subvención o ayuda pública para actividad sanitaria. "
            "Debe: cuenta 430 (organismo concedente) o 570 (bancos, si ya "
            "ingresado). Haber: cuenta 740 (subvenciones)."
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


def obtener_arquetipo_sanidad_privada(arquetipo_id: str) -> Optional[ArquetipoSectorial]:
    """Obtiene un arquetipo de sanidad privada por su ID."""
    return ARQUETIPOS_SANIDAD_PRIVADA.get(arquetipo_id)


def listar_arquetipos_sanidad_privada() -> tuple[ArquetipoSectorial, ...]:
    """Lista todos los arquetipos de sanidad privada."""
    return tuple(ARQUETIPOS_SANIDAD_PRIVADA.values())


def verificar_cuadratura_arquetipo_sanidad_privada(arq: ArquetipoSectorial) -> bool:
    """Verifica que el arquetipo tenga doble entrada cuadrada."""
    return bool(arq.cuentas_debe) and bool(arq.cuentas_haber)
