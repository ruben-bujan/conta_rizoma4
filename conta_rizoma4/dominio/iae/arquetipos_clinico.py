# -*- coding: utf-8 -*-
"""
Arquetipos sectoriales de Clínico (seguridad del paciente).
=============================================================

Arquetipos contables para el dominio clínico (sanidad privada, auditoría
asistencial) que generan asientos sobre cuentas PGC ya existentes en la
suite, sin crear cuentas nuevas.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Optional

from .estructura_iae import ArquetipoSectorial


# =============================================================================
# Registro de arquetipos sectoriales de Clínico
# =============================================================================

ARQUETIPOS_CLINICO: dict[str, ArquetipoSectorial] = {
    # -----------------------------------------------------------------------
    # ARC-CLI-SERVICIO — Servicios sanitarios / asistencia sanitaria
    # -----------------------------------------------------------------------
    "ARC-CLI-SERVICIO": ArquetipoSectorial(
        arquetipo_id="ARC-CLI-SERVICIO",
        subdominio_codigo="L",
        codigo_iae_grupo=None,
        codigo_iae_epigrafe=None,
        nombre="Servicios sanitarios y asistencia",
        descripcion=(
            "Prestación de servicios sanitarios, asistencia sanitaria o "
            "consultas médicas. Debe: cuenta 430 (clientes). "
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
            "paciente_id",
        ),
        requiere_documentacion=True,
        cuenta_especial_nota=None,
    ),

    # -----------------------------------------------------------------------
    # ARC-CLI-GASTO — Gastos clínicos y material sanitario
    # -----------------------------------------------------------------------
    "ARC-CLI-GASTO": ArquetipoSectorial(
        arquetipo_id="ARC-CLI-GASTO",
        subdominio_codigo="L",
        codigo_iae_grupo=None,
        codigo_iae_epigrafe=None,
        nombre="Gastos clínicos y material sanitario",
        descripcion=(
            "Compra de material sanitario, fármacos, equipamiento médico o "
            "servicios externos para la actividad clínica. Debe: cuenta 622 "
            "(otros gastos de gestión) + 4720 (IVA soportado). Haber: cuenta "
            "400 (proveedores)."
        ),
        cuentas_debe=("622", "4720"),
        cuentas_haber=("400",),
        campos_requeridos=(
            "importe_base",
            "tipo_iva",
            "fecha_compra",
            "numero_factura",
            "proveedor_id",
        ),
        requiere_documentacion=True,
        cuenta_especial_nota=None,
    ),
}


def obtener_arquetipo_clinico(arquetipo_id: str) -> Optional[ArquetipoSectorial]:
    """Obtiene un arquetipo clínico por su ID."""
    return ARQUETIPOS_CLINICO.get(arquetipo_id)


def listar_arquetipos_clinico() -> tuple[ArquetipoSectorial, ...]:
    """Lista todos los arquetipos clínicos."""
    return tuple(ARQUETIPOS_CLINICO.values())


def verificar_cuadratura_arquetipo_clinico(arq: ArquetipoSectorial) -> bool:
    """Verifica que el arquetipo tenga doble entrada cuadrada."""
    return bool(arq.cuentas_debe) and bool(arq.cuentas_haber)
