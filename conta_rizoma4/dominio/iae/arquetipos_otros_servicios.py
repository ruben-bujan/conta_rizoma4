# -*- coding: utf-8 -*-
"""
Arquetipos sectoriales de Otros servicios (IAE División 9, Sección 1ª).
========================================================================

Arquetipos contables para otros servicios que generan asientos sobre cuentas
PGC ya existentes en la suite, sin crear cuentas nuevas.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Optional

from .estructura_iae import ArquetipoSectorial


# =============================================================================
# Registro de arquetipos sectoriales de Otros servicios
# =============================================================================

ARQUETIPOS_OTROS_SERVICIOS: dict[str, ArquetipoSectorial] = {
    # -----------------------------------------------------------------------
    # ARC-OTROS-SERVICIO — Prestación de otros servicios (ingreso)
    # -----------------------------------------------------------------------
    "ARC-OTROS-SERVICIO": ArquetipoSectorial(
        arquetipo_id="ARC-OTROS-SERVICIO",
        subdominio_codigo="9",
        codigo_iae_grupo="910",
        codigo_iae_epigrafe=None,
        nombre="Prestación de otros servicios",
        descripcion=(
            "Prestación de otros servicios no incluidos en divisiones "
            "anteriores. Debe: cuenta 430 (clientes). Haber: cuenta 700 "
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
    # ARC-OTROS-COBRACLIENTE — Cobro a cliente (tesorería)
    # -----------------------------------------------------------------------
    "ARC-OTROS-COBRACLIENTE": ArquetipoSectorial(
        arquetipo_id="ARC-OTROS-COBRACLIENTE",
        subdominio_codigo="9",
        codigo_iae_grupo="910",
        codigo_iae_epigrafe=None,
        nombre="Cobro a cliente",
        descripcion=(
            "Cobro de una factura de servicios emitida. Debe: cuenta 570 "
            "(bancos/caja). Haber: cuenta 430 (clientes, abono de deuda)."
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


def obtener_arquetipo_otros_servicios(arquetipo_id: str) -> Optional[ArquetipoSectorial]:
    """Obtiene un arquetipo de otros servicios por su ID."""
    return ARQUETIPOS_OTROS_SERVICIOS.get(arquetipo_id)


def listar_arquetipos_otros_servicios() -> tuple[ArquetipoSectorial, ...]:
    """Lista todos los arquetipos de otros servicios."""
    return tuple(ARQUETIPOS_OTROS_SERVICIOS.values())


def verificar_cuadratura_arquetipo_otros_servicios(arq: ArquetipoSectorial) -> bool:
    """Verifica que el arquetipo tenga doble entrada cuadrada."""
    return bool(arq.cuentas_debe) and bool(arq.cuentas_haber)
