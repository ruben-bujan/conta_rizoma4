# -*- coding: utf-8 -*-
"""
Arquetipos sectoriales de Educación (centros docentes, matrículas, subvenciones).
=================================================================================

Arquetipos contables para el dominio de educación que generan asientos sobre
cuentas PGC ya existentes en la suite, sin crear cuentas nuevas.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Optional

from .estructura_iae import ArquetipoSectorial


# =============================================================================
# Registro de arquetipos sectoriales de Educación
# =============================================================================

ARQUETIPOS_EDUCACION: dict[str, ArquetipoSectorial] = {
    # -----------------------------------------------------------------------
    # ARC-EDU-MATRICULA — Matrícula / prestación de servicio educativo
    # -----------------------------------------------------------------------
    "ARC-EDU-MATRICULA": ArquetipoSectorial(
        arquetipo_id="ARC-EDU-MATRICULA",
        subdominio_codigo="E",
        codigo_iae_grupo=None,
        codigo_iae_epigrafe=None,
        nombre="Matrícula y servicio educativo",
        descripcion=(
            "Prestación de servicios de enseñanza (matrícula, cursos, formación). "
            "Debe: cuenta 430 (clientes/alumnos). Haber: cuenta 700 "
            "(prestación de servicios) + 4721 (IVA repercutido)."
        ),
        cuentas_debe=("430",),
        cuentas_haber=("700", "4721"),
        campos_requeridos=(
            "importe_base",
            "tipo_iva",
            "fecha_matricula",
            "numero_factura",
            "alumno_id",
        ),
        requiere_documentacion=True,
        cuenta_especial_nota=None,
    ),

    # -----------------------------------------------------------------------
    # ARC-EDU-GASTO — Gastos de funcionamiento del centro educativo
    # -----------------------------------------------------------------------
    "ARC-EDU-GASTO": ArquetipoSectorial(
        arquetipo_id="ARC-EDU-GASTO",
        subdominio_codigo="E",
        codigo_iae_grupo=None,
        codigo_iae_epigrafe=None,
        nombre="Gastos de centro educativo",
        descripcion=(
            "Gastos de funcionamiento del centro educativo (material didáctico, "
            "energía, mantenimiento). Debe: cuenta 625 (gastos de suministros) "
            "+ 4720 (IVA soportado). Haber: cuenta 400 (proveedores)."
        ),
        cuentas_debe=("625", "4720"),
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
    # ARC-EDU-SUBVENCION — Subvenciones públicas educativas
    # -----------------------------------------------------------------------
    "ARC-EDU-SUBVENCION": ArquetipoSectorial(
        arquetipo_id="ARC-EDU-SUBVENCION",
        subdominio_codigo="E",
        codigo_iae_grupo=None,
        codigo_iae_epigrafe=None,
        nombre="Subvención pública educativa",
        descripcion=(
            "Ingreso por subvención o ayuda pública para actividad educativa. "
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


def obtener_arquetipo_educacion(arquetipo_id: str) -> Optional[ArquetipoSectorial]:
    """Obtiene un arquetipo de educación por su ID."""
    return ARQUETIPOS_EDUCACION.get(arquetipo_id)


def listar_arquetipos_educacion() -> tuple[ArquetipoSectorial, ...]:
    """Lista todos los arquetipos de educación."""
    return tuple(ARQUETIPOS_EDUCACION.values())


def verificar_cuadratura_arquetipo_educacion(arq: ArquetipoSectorial) -> bool:
    """Verifica que el arquetipo tenga doble entrada cuadrada."""
    return bool(arq.cuentas_debe) and bool(arq.cuentas_haber)
