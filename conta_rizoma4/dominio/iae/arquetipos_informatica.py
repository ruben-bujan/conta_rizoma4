# -*- coding: utf-8 -*-
"""
Arquetipos sectoriales de Informática (tronco TI / desarrollo de software).
=============================================================================

Arquetipos contables para el dominio informático que generan asientos sobre
cuentas PGC ya existentes en la suite, sin crear cuentas nuevas.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Optional

from .estructura_iae import ArquetipoSectorial


# =============================================================================
# Registro de arquetipos sectoriales de Informática
# =============================================================================

ARQUETIPOS_INFORMATICA: dict[str, ArquetipoSectorial] = {
    # -----------------------------------------------------------------------
    # ARC-INF-SERVICIO — Servicios informáticos / desarrollo de software
    # -----------------------------------------------------------------------
    "ARC-INF-SERVICIO": ArquetipoSectorial(
        arquetipo_id="ARC-INF-SERVICIO",
        subdominio_codigo="I",
        codigo_iae_grupo=None,
        codigo_iae_epigrafe=None,
        nombre="Servicios informáticos y desarrollo de software",
        descripcion=(
            "Prestación de servicios informáticos, desarrollo de software o "
            "consultoría TI. Debe: cuenta 430 (clientes). "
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
            "proyecto_id",
        ),
        requiere_documentacion=True,
        cuenta_especial_nota=None,
    ),

    # -----------------------------------------------------------------------
    # ARC-INF-GASTO — Gastos informáticos y licencias de software
    # -----------------------------------------------------------------------
    "ARC-INF-GASTO": ArquetipoSectorial(
        arquetipo_id="ARC-INF-GASTO",
        subdominio_codigo="I",
        codigo_iae_grupo=None,
        codigo_iae_epigrafe=None,
        nombre="Gastos informáticos y licencias de software",
        descripcion=(
            "Compra de licencias de software, hardware, servicios en la nube o "
            "gasto en infraestructura informática. Debe: cuenta 622 (otros "
            "gastos de gestión) + 4720 (IVA soportado). Haber: cuenta 400 "
            "(proveedores)."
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


def obtener_arquetipo_informatica(arquetipo_id: str) -> Optional[ArquetipoSectorial]:
    """Obtiene un arquetipo de informática por su ID."""
    return ARQUETIPOS_INFORMATICA.get(arquetipo_id)


def listar_arquetipos_informatica() -> tuple[ArquetipoSectorial, ...]:
    """Lista todos los arquetipos de informática."""
    return tuple(ARQUETIPOS_INFORMATICA.values())


def verificar_cuadratura_arquetipo_informatica(arq: ArquetipoSectorial) -> bool:
    """Verifica que el arquetipo tenga doble entrada cuadrada."""
    return bool(arq.cuentas_debe) and bool(arq.cuentas_haber)
