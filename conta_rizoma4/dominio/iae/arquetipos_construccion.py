# -*- coding: utf-8 -*-
"""
Arquetipos sectoriales de Construcción (IAE División 5, Sección 1ª).
====================================================================

Arquetipos contables para empresas constructoras (edificación y obra civil)
que generan asientos sobre cuentas PGC ya existentes en la suite.

Cada arquetipo define:
  - cuentas_debe / cuentas_haber: cuentas PGC existentes (no se crean nuevas)
  - campos_requeridos: datos que debe aportar el usuario
  - requiere_documentacion: si necesita documento soporte
  - cuenta_especial_nota: nota sobre cuentas especiales PGC permitidas para
    este tipo de empresa (ej. 436 obra ejecutada pendiente de certificar)

Todos los asientos generados por estos arquetipos cumplen doble entrada
cuadrada (suma debe = suma haber).
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Optional

from .estructura_iae import ArquetipoSectorial, SUBDOMINIOS_IAE


# =============================================================================
# Registro de arquetipos sectoriales de Construcción
# =============================================================================

ARQUETIPOS_CONSTRUCCION: dict[str, ArquetipoSectorial] = {
    # -----------------------------------------------------------------------
    # ARC-CON-CERTIFICACION — Certificación de avance de obra (ingreso)
    # -----------------------------------------------------------------------
    "ARC-CON-CERTIFICACION": ArquetipoSectorial(
        arquetipo_id="ARC-CON-CERTIFICACION",
        subdominio_codigo="5",
        codigo_iae_grupo="510",
        codigo_iae_epigrafe=None,
        nombre="Certificación de avance de obra",
        descripcion=(
            "Ingreso por certificación de obra ejecutada y pendiente de "
            "facturar o ya facturada. Usa cuenta 430 (clientes) en debe y "
            "cuenta 700 (ventas de obra) + 4721 (IVA repercutido) en haber. "
            "Si la obra está ejecutada pero aún no se puede facturar por no "
            "cumplir hitos de facturación, se usa la cuenta 436 (obra "
            "ejecutada pendiente de recibir o facturar), especial para "
            "empresas constructoras según PGC."
        ),
        cuentas_debe=("430",),
        cuentas_haber=("700", "4721"),
        campos_requeridos=(
            "importe_base",
            "tipo_iva",
            "fecha_certificado",
            "numero_certificado",
            "obra_id",
        ),
        requiere_documentacion=True,
        cuenta_especial_nota=(
            "Cuenta 436 (obra ejecutada pendiente de recibir o facturar): "
            "permitida para empresas constructoras cuando la obra está "
            "ejecutada pero no cumple requisitos de devengo para facturar. "
            "No sigue el criterio general de devengo."
        ),
    ),

    # -----------------------------------------------------------------------
    # ARC-CON-OBRA-EJECUTADA-PENDIENTE — Obra ejecutada pendiente de facturar
    # -----------------------------------------------------------------------
    "ARC-CON-OBRA-EJECUTADA-PENDIENTE": ArquetipoSectorial(
        arquetipo_id="ARC-CON-OBRA-EJECUTADA-PENDIENTE",
        subdominio_codigo="5",
        codigo_iae_grupo="510",
        codigo_iae_epigrafe=None,
        nombre="Obra ejecutada pendiente de recibir o facturar",
        descripcion=(
            "Asiento de reconocimiento de obra ejecutada que aún no puede "
            "facturarse por no alcanzar hitos de facturación contractual. "
            "Debe: cuenta 436 (obra ejecutada pendiente de recibir o "
            "facturar). Haber: cuenta 700 (ventas de obra). Esta cuenta es "
            "especial del PGC para empresas constructoras y no sigue el "
            "criterio general de devengo."
        ),
        cuentas_debe=("436",),
        cuentas_haber=("700",),
        campos_requeridos=(
            "importe_obra_ejecutada",
            "fecha_ejecucion",
            "obra_id",
            "motivo_no_facturacion",
        ),
        requiere_documentacion=True,
        cuenta_especial_nota=(
            "Cuenta 436 exclusiva para empresas constructoras. Requiere "
            "justificación documental de que la obra está ejecutada pero no "
            "es facturable aún por términos contractuales."
        ),
    ),

    # -----------------------------------------------------------------------
    # ARC-CON-SUBCONTRATA — Pago a subcontrata de obra
    # -----------------------------------------------------------------------
    "ARC-CON-SUBCONTRATA": ArquetipoSectorial(
        arquetipo_id="ARC-CON-SUBCONTRATA",
        subdominio_codigo="5",
        codigo_iae_grupo="510",
        codigo_iae_epigrafe=None,
        nombre="Pago a subcontrata de obra",
        descripcion=(
            "Gasto por subcontratación de parte de la obra. Debe: cuenta "
            "600 (compras de obras) + 4720 (IVA soportado). Haber: cuenta "
            "400 (proveedores)."
        ),
        cuentas_debe=("600", "4720"),
        cuentas_haber=("400",),
        campos_requeridos=(
            "importe_base",
            "tipo_iva",
            "fecha_factura",
            "numero_factura",
            "proveedor_id",
            "subcontrata_id",
            "obra_id",
        ),
        requiere_documentacion=True,
    ),

    # -----------------------------------------------------------------------
    # ARC-CON-MATERIALES — Compra de materiales para obra
    # -----------------------------------------------------------------------
    "ARC-CON-MATERIALES": ArquetipoSectorial(
        arquetipo_id="ARC-CON-MATERIALES",
        subdominio_codigo="5",
        codigo_iae_grupo="510",
        codigo_iae_epigrafe=None,
        nombre="Compra de materiales para obra",
        descripcion=(
            "Compra de materiales de construcción. Debe: cuenta 600 "
            "(compras) + 4720 (IVA soportado). Haber: cuenta 400 "
            "(proveedores)."
        ),
        cuentas_debe=("600", "4720"),
        cuentas_haber=("400",),
        campos_requeridos=(
            "importe_base",
            "tipo_iva",
            "fecha",
            "numero_factura",
            "proveedor_id",
            "almacen_obra",
        ),
        requiere_documentacion=True,
    ),

    # -----------------------------------------------------------------------
    # ARC-CON-MAQUINARIA — Alquiler de maquinaria para obra
    # -----------------------------------------------------------------------
    "ARC-CON-MAQUINARIA": ArquetipoSectorial(
        arquetipo_id="ARC-CON-MAQUINARIA",
        subdominio_codigo="5",
        codigo_iae_grupo="510",
        codigo_iae_epigrafe=None,
        nombre="Alquiler de maquinaria para obra",
        descripcion=(
            "Alquiler de maquinaria y equipos para obra. Debe: cuenta 620 "
            "(servicios exteriores) + 4720 (IVA soportado). Haber: cuenta "
            "400 (proveedores)."
        ),
        cuentas_debe=("620", "4720"),
        cuentas_haber=("400",),
        campos_requeridos=(
            "importe",
            "tipo_iva",
            "fecha",
            "numero_factura",
            "proveedor_id",
            "periodo_alquiler",
            "obra_id",
        ),
        requiere_documentacion=True,
    ),

    # -----------------------------------------------------------------------
    # ARC-CON-NOMINA-OBRA — Nóminas de personal de obra
    # -----------------------------------------------------------------------
    "ARC-CON-NOMINA-OBRA": ArquetipoSectorial(
        arquetipo_id="ARC-CON-NOMINA-OBRA",
        subdominio_codigo="5",
        codigo_iae_grupo="510",
        codigo_iae_epigrafe=None,
        nombre="Nómina de personal de obra",
        descripcion=(
            "Retribución al personal dedicado a obra. Debe: cuenta 640 "
            "(sueldos y salarios) + 476 (seguridad social a cargo de la "
            "empresa). Haber: cuenta 4750 (IRPF retenido) + 570 (bancos, "
            "liquido a pagar al empleado)."
        ),
        cuentas_debe=("640", "476"),
        cuentas_haber=("4750", "570"),
        campos_requeridos=(
            "importe_bruto",
            "retencion_irpf",
            "cotizacion_ss",
            "fecha_nomina",
            "empleado_id",
            "obra_id",
        ),
        requiere_documentacion=True,
    ),

    # -----------------------------------------------------------------------
    # ARC-CON-ENERGIA-OBRA — Suministros de energía para obra
    # -----------------------------------------------------------------------
    "ARC-CON-ENERGIA-OBRA": ArquetipoSectorial(
        arquetipo_id="ARC-CON-ENERGIA-OBRA",
        subdominio_codigo="5",
        codigo_iae_grupo="510",
        codigo_iae_epigrafe=None,
        nombre="Suministros de energía para obra",
        descripcion=(
            "Suministros de energía (electricidad, gas, combustible) para "
            "obra. Debe: cuenta 625 (servicios de suministros) o 626 "
            "(combustibles y lubricantes) + 4720 (IVA soportado). Haber: "
            "cuenta 400 (proveedores)."
        ),
        cuentas_debe=("625", "4720"),
        cuentas_haber=("400",),
        campos_requeridos=(
            "importe",
            "tipo_iva",
            "fecha",
            "numero_factura",
            "suministro_id",
            "obra_id",
        ),
        requiere_documentacion=True,
    ),

    # -----------------------------------------------------------------------
    # ARC-CON-TRASLADO-INTERNO — Movimiento de fondos entre obras
    # -----------------------------------------------------------------------
    "ARC-CON-TRASLADO-INTERNO": ArquetipoSectorial(
        arquetipo_id="ARC-CON-TRASLADO-INTERNO",
        subdominio_codigo="5",
        codigo_iae_grupo="510",
        codigo_iae_epigrafe=None,
        nombre="Traslado interno de fondos entre obras",
        descripcion=(
            "Movimiento de tesorería entre dos obras de la misma empresa. "
            "No genera gasto ni ingreso, solo desplazamiento de fondos. "
            "Debe: cuenta 570/130 de la obra destino. Haber: cuenta "
            "570/130 de la obra origen."
        ),
        cuentas_debe=("570",),
        cuentas_haber=("570",),
        campos_requeridos=(
            "importe",
            "fecha",
            "obra_origen_id",
            "obra_destino_id",
        ),
        requiere_documentacion=False,
    ),
}


def obtener_arquetipo_construccion(arquetipo_id: str) -> Optional[ArquetipoSectorial]:
    """Obtiene un arquetipo de construcción por su ID."""
    return ARQUETIPOS_CONSTRUCCION.get(arquetipo_id)


def listar_arquetipos_construccion() -> tuple[ArquetipoSectorial, ...]:
    """Lista todos los arquetipos de construcción."""
    return tuple(ARQUETIPOS_CONSTRUCCION.values())


def verificar_cuadratura_arquetipo(arq: ArquetipoSectorial) -> bool:
    """
    Verifica que un arquetipo tenga doble entrada cuadrada.

    Como no conocemos los importes, verificamos que haya al menos una cuenta
    en debe y una en haber. La cuadratura real se verifica al aplicar con
    importes concretos.
    """
    return bool(arq.cuentas_debe) and bool(arq.cuentas_haber)
