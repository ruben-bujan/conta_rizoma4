# -*- coding: utf-8 -*-
"""
Arquetipos sectoriales de Energía y agua (IAE División 1, Sección 1ª).
=======================================================================

Arquetipos contables para empresas de energía y agua que generan asientos
sobre cuentas PGC ya existentes en la suite, sin crear cuentas nuevas.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Optional

from .estructura_iae import ArquetipoSectorial


# =============================================================================
# Registro de arquetipos sectoriales de Energía y agua
# =============================================================================

ARQUETIPOS_ENERGIA: dict[str, ArquetipoSectorial] = {
    # -----------------------------------------------------------------------
    # ARC-ENE-SERVICIO — Suministro de energía y agua (ingreso)
    # -----------------------------------------------------------------------
    "ARC-ENE-SERVICIO": ArquetipoSectorial(
        arquetipo_id="ARC-ENE-SERVICIO",
        subdominio_codigo="1",
        codigo_iae_grupo="110",
        codigo_iae_epigrafe=None,
        nombre="Suministro de energía y agua",
        descripcion=(
            "Prestación de servicios de suministro de energía eléctrica, gas "
            "o agua. Debe: cuenta 430 (clientes). Haber: cuenta 700 (ventas "
            "de servicios) + 4721 (IVA repercutido)."
        ),
        cuentas_debe=("430",),
        cuentas_haber=("700", "4721"),
        campos_requeridos=(
            "importe_base",
            "tipo_iva",
            "fecha_servicio",
            "numero_factura",
            "cliente_id",
            "suministro_id",
        ),
        requiere_documentacion=True,
        cuenta_especial_nota=None,
    ),

    # -----------------------------------------------------------------------
    # ARC-ENE-COBRACLIENTE — Cobro a cliente (tesorería)
    # -----------------------------------------------------------------------
    "ARC-ENE-COBRACLIENTE": ArquetipoSectorial(
        arquetipo_id="ARC-ENE-COBRACLIENTE",
        subdominio_codigo="1",
        codigo_iae_grupo="110",
        codigo_iae_epigrafe=None,
        nombre="Cobro a cliente",
        descripcion=(
            "Cobro de una factura de suministro emitida. Debe: cuenta 570 "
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


def obtener_arquetipo_energia(arquetipo_id: str) -> Optional[ArquetipoSectorial]:
    """Obtiene un arquetipo de energía y agua por su ID."""
    return ARQUETIPOS_ENERGIA.get(arquetipo_id)


def listar_arquetipos_energia() -> tuple[ArquetipoSectorial, ...]:
    """Lista todos los arquetipos de energía y agua."""
    return tuple(ARQUETIPOS_ENERGIA.values())


def verificar_cuadratura_arquetipo_energia(arq: ArquetipoSectorial) -> bool:
    """Verifica que el arquetipo tenga doble entrada cuadrada."""
    return bool(arq.cuentas_debe) and bool(arq.cuentas_haber)
