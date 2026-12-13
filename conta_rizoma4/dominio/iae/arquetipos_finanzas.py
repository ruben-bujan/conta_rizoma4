# -*- coding: utf-8 -*-
"""
Arquetipos sectoriales de Instituciones financieras, seguros, servicios y
alquileres (IAE División 8, Sección 1ª).
==============================================================================

Arquetipos contables para el sector financiero, seguros, servicios a empresas
y alquileres que generan asientos sobre cuentas PGC ya existentes en la
suite, sin crear cuentas nuevas.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Optional

from .estructura_iae import ArquetipoSectorial


# =============================================================================
# Registro de arquetipos sectoriales de Finanzas y seguros
# =============================================================================

ARQUETIPOS_FINANZAS: dict[str, ArquetipoSectorial] = {
    # -----------------------------------------------------------------------
    # ARC-FIN-SERVICIO — Servicios financieros y de seguros (ingreso)
    # -----------------------------------------------------------------------
    "ARC-FIN-SERVICIO": ArquetipoSectorial(
        arquetipo_id="ARC-FIN-SERVICIO",
        subdominio_codigo="8",
        codigo_iae_grupo="810",
        codigo_iae_epigrafe=None,
        nombre="Servicios financieros, de seguros y alquileres",
        descripcion=(
            "Prestación de servicios financieros, de seguros, asesoría a "
            "empresas y alquileres. Debe: cuenta 430 (clientes). Haber: "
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
            "contrato_id",
        ),
        requiere_documentacion=True,
        cuenta_especial_nota=None,
    ),

    # -----------------------------------------------------------------------
    # ARC-FIN-COBRACLIENTE — Cobro a cliente (tesorería)
    # -----------------------------------------------------------------------
    "ARC-FIN-COBRACLIENTE": ArquetipoSectorial(
        arquetipo_id="ARC-FIN-COBRACLIENTE",
        subdominio_codigo="8",
        codigo_iae_grupo="810",
        codigo_iae_epigrafe=None,
        nombre="Cobro a cliente",
        descripcion=(
            "Cobro de una factura de servicios financieros emitida. Debe: "
            "cuenta 570 (bancos/caja). Haber: cuenta 430 (clientes, abono de "
            "deuda)."
        ),
        cuentas_debe=("570",),
        cuentas_haber=("430",),
        campos_requeridos=(
            "importe",
            "fecha_cobro",
            "numero_factura",
            "cliente_id",
            "medio_pago",
        ),
        requiere_documentacion=False,
        cuenta_especial_nota=None,
    ),
}


def obtener_arquetipo_finanzas(arquetipo_id: str) -> Optional[ArquetipoSectorial]:
    """Obtiene un arquetipo de finanzas y seguros por su ID."""
    return ARQUETIPOS_FINANZAS.get(arquetipo_id)


def listar_arquetipos_finanzas() -> tuple[ArquetipoSectorial, ...]:
    """Lista todos los arquetipos de finanzas y seguros."""
    return tuple(ARQUETIPOS_FINANZAS.values())


def verificar_cuadratura_arquetipo_finanzas(arq: ArquetipoSectorial) -> bool:
    """Verifica que el arquetipo tenga doble entrada cuadrada."""
    return bool(arq.cuentas_debe) and bool(arq.cuentas_haber)
