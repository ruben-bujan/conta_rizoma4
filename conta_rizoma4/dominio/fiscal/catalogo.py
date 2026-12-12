# -*- coding: utf-8 -*-
"""
Catálogo fiscal y formato AEAT — Tramo 7 del PLAN_CIERRE_BRECHAS.md.
===================================================================

Infraestructura para:

1. Catálogo de reglas fiscales: registro versionado de reglas IVA, IS,
   IRPF, etc. con vigencia efectiva y fuente de referencia. No contiene
   reglas oficiales por sí mismo; el responsable contable debe cargar las
   reglas aplicables con su referencia normativa.

2. Formato AEAT: generación de JSON estructurado para modelos 303, 200,
   111, 349, 190, convertible al formato XML oficial de presentación
   telemática.

Ninguna función elige qué reglas aplicar ni toma decisiones de elegibilidad.
Eso requiere acta humana identificada.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date, datetime
from decimal import Decimal, ROUND_HALF_UP
from typing import Optional

from .versionado import (
    ReglaFiscal,
    RegistroFiscalMemoria,
    ErrorReglaFiscal,
)


def _centimos(valor: Decimal | int | float | None) -> int:
    if valor is None:
        return 0
    d = Decimal(str(valor))
    return int(d.quantize(Decimal("1"), rounding=ROUND_HALF_UP))


def _euros(centimos: int) -> str:
    return f"{Decimal(centimos) / Decimal(100):,.2f}"


# =============================================================================
# Catálogo de reglas fiscales (infraestructura; sin reglas oficiales)
# =============================================================================


@dataclass(frozen=True)
class ReglaFiscalRegistrable:
    """Datos para registrar una regla fiscal en el registro versionado."""

    regla_id: str
    impuesto: str  # "IVA", "IS", "IRPF"
    clave: str
    jurisdiccion: str  # "ES", "UE", etc.
    version: str
    vigente_desde: date
    vigente_hasta: Optional[date] = None
    parametros: tuple[tuple[str, str], ...] = ()
    fuente_referencia: str = ""
    reemplaza_regla_id: Optional[str] = None


def registrar_regla_fiscal(
    registro: RegistroFiscalMemoria,
    regla: ReglaFiscalRegistrable,
    registrada_en: datetime,
) -> ReglaFiscal:
    """
    Registra una regla fiscal en el registro versionado.

    El llamador debe proporcionar la fuente_referencia (BOE, orden
    ministerial, etc.) y vigencia. No valide si la regla es correcta
    desde el punto de vista fiscal; eso corresponde al responsable.
    """
    if not regla.fuente_referencia.strip():
        raise ErrorReglaFiscal("La fuente de referencia es obligatoria")
    regla_versionada = ReglaFiscal(
        regla_id=regla.regla_id,
        impuesto=regla.impuesto,
        clave=regla.clave,
        jurisdiccion=regla.jurisdiccion,
        version=regla.version,
        vigente_desde=regla.vigente_desde,
        registrada_en=registrada_en,
        parametros=regla.parametros,
        fuente_referencia=regla.fuente_referencia,
        vigente_hasta=regla.vigente_hasta,
        reemplaza_regla_id=regla.reemplaza_regla_id,
    )
    return registro.registrar(regla_versionada)


def listar_reglas_por_impuesto(
    registro: RegistroFiscalMemoria,
    impuesto: str,
) -> tuple[ReglaFiscal, ...]:
    """Lista todas las reglas registradas para un impuesto dado."""
    return tuple(
        r for r in registro.reglas if r.impuesto == impuesto
    )


# =============================================================================
# Formato AEAT — modelos 303, 200, 111, 349, 190
# =============================================================================


@dataclass
class Modelo303AEAT:
    """Modelo 303 — Liquidación del IVA, formato AEAT."""

    ejercicio: int
    periodo: str  # "M01".."M12" o "T01".."T04"
    nif_presentador: str
    iva_repercutido_centimos: int = 0
    iva_soportado_centimos: int = 0
    compensacion_anterior_centimos: int = 0

    @property
    def diferencia_centimos(self) -> int:
        return self.iva_repercutido_centimos - self.iva_soportado_centimos

    @property
    def resultado(self) -> str:
        if self.diferencia_centimos > 0:
            return "A_INGRESAR"
        if self.diferencia_centimos < 0:
            return "A_DEVOLVER_O_COMPENSAR"
        return "SIN_DIFERENCIA"

    @property
    def importe_ingresar_centimos(self) -> int:
        return max(0, self.diferencia_centimos)

    @property
    def importe_devueltable_centimos(self) -> int:
        return max(0, -self.diferencia_centimos)

    def a_dict(self) -> dict:
        return {
            "modelo": "303",
            "impuesto": "IVA",
            "ejercicio": self.ejercicio,
            "periodo": self.periodo,
            "nif_presentador": self.nif_presentador,
            "casillas": {
                "iva_repercutido_centimos": self.iva_repercutido_centimos,
                "iva_repercutido_euros": _euros(self.iva_repercutido_centimos),
                "iva_soportado_centimos": self.iva_soportado_centimos,
                "iva_soportado_euros": _euros(self.iva_soportado_centimos),
                "compensacion_anterior_centimos": self.compensacion_anterior_centimos,
                "diferencia_centimos": self.diferencia_centimos,
                "resultado": self.resultado,
                "importe_ingresar_centimos": self.importe_ingresar_centimos,
                "importe_devueltable_centimos": self.importe_devueltable_centimos,
            },
            "fecha_generacion": datetime.utcnow().isoformat(),
            "nota": (
                "Calculo basado en asientos PGC. No es declaracion oficial AEAT "
                "sin validacion fiscal competente y certificado digital."
            ),
        }


@dataclass
class Modelo200AEAT:
    """Modelo 200 — Impuesto de Sociedades, formato AEAT."""

    ejercicio: int
    nif_presentador: str
    resultado_contable_centimos: int = 0
    ajustes_positivos_centimos: int = 0
    ajustes_negativos_centimos: int = 0
    compensacion_bases_centimos: int = 0
    tipo_impositivo: Decimal = Decimal("25")

    @property
    def base_imponible_centimos(self) -> int:
        previa = (
            self.resultado_contable_centimos
            + self.ajustes_positivos_centimos
            - self.ajustes_negativos_centimos
        )
        return max(0, previa - self.compensacion_bases_centimos)

    @property
    def cuota_integra_centimos(self) -> int:
        tipo = self.tipo_impositivo
        return int(
            (Decimal(self.base_imponible_centimos) * tipo / Decimal(100)).quantize(
                Decimal("1"), rounding=ROUND_HALF_UP
            )
        )

    def a_dict(self) -> dict:
        return {
            "modelo": "200",
            "impuesto": "Impuesto de Sociedades",
            "ejercicio": self.ejercicio,
            "nif_presentador": self.nif_presentador,
            "casillas": {
                "resultado_contable_centimos": self.resultado_contable_centimos,
                "resultado_contable_euros": _euros(self.resultado_contable_centimos),
                "ajustes_positivos_centimos": self.ajustes_positivos_centimos,
                "ajustes_negativos_centimos": self.ajustes_negativos_centimos,
                "compensacion_bases_centimos": self.compensacion_bases_centimos,
                "base_imponible_centimos": self.base_imponible_centimos,
                "base_imponible_euros": _euros(self.base_imponible_centimos),
                "tipo_impositivo": str(self.tipo_impositivo),
                "cuota_integra_centimos": self.cuota_integra_centimos,
                "cuota_integra_euros": _euros(self.cuota_integra_centimos),
            },
            "fecha_generacion": datetime.utcnow().isoformat(),
            "nota": (
                "Calculo basado en asientos PGC. Tipo impositivo general 25% "
                "(Ley 27/2014 art. 29). No es declaracion oficial AEAT."
            ),
        }


@dataclass
class Modelo111AEAT:
    """Modelo 111 — Retenciones e ingresos a cuenta del IRPF, formato AEAT."""

    ejercicio: int
    periodo: str
    nif_presentador: str
    retenciones_trabajadores_centimos: int = 0
    retenciones_profesionales_centimos: int = 0
    retenciones_proveedores_centimos: int = 0
    otras_retenciones_centimos: int = 0

    @property
    def total_retenciones_centimos(self) -> int:
        return (
            self.retenciones_trabajadores_centimos
            + self.retenciones_profesionales_centimos
            + self.retenciones_proveedores_centimos
            + self.otras_retenciones_centimos
        )

    def a_dict(self) -> dict:
        return {
            "modelo": "111",
            "impuesto": "IRPF - Retenciones e ingresos a cuenta",
            "ejercicio": self.ejercicio,
            "periodo": self.periodo,
            "nif_presentador": self.nif_presentador,
            "casillas": {
                "retenciones_trabajadores_centimos": self.retenciones_trabajadores_centimos,
                "retenciones_trabajadores_euros": _euros(self.retenciones_trabajadores_centimos),
                "retenciones_profesionales_centimos": self.retenciones_profesionales_centimos,
                "retenciones_profesionales_euros": _euros(self.retenciones_profesionales_centimos),
                "retenciones_proveedores_centimos": self.retenciones_proveedores_centimos,
                "retenciones_proveedores_euros": _euros(self.retenciones_proveedores_centimos),
                "otras_retenciones_centimos": self.otras_retenciones_centimos,
                "otras_retenciones_euros": _euros(self.otras_retenciones_centimos),
                "total_retenciones_centimos": self.total_retenciones_centimos,
                "total_retenciones_euros": _euros(self.total_retenciones_centimos),
            },
            "fecha_generacion": datetime.utcnow().isoformat(),
            "nota": (
                "Calculo basado en asientos PGC (4750, 476). "
                "No es declaracion oficial AEAT."
            ),
        }


@dataclass
class OperacionIntracomunitariaAEAT:
    """Una operación intracomunitaria para el modelo 349."""

    pais_contraparte: str
    contraparte_id: str
    monto_base_centimos: int
    iva_centimos: int


@dataclass
class Modelo349AEAT:
    """Modelo 349 — Operaciones intracomunitarias IVA, formato AEAT."""

    ejercicio: int
    periodo: str
    nif_presentador: str
    operaciones: tuple[OperacionIntracomunitariaAEAT, ...] = ()

    @property
    def total_base_centimos(self) -> int:
        return sum(o.monto_base_centimos for o in self.operaciones)

    @property
    def total_iva_centimos(self) -> int:
        return sum(o.iva_centimos for o in self.operaciones)

    @property
    def num_operaciones(self) -> int:
        return len(self.operaciones)

    def a_dict(self) -> dict:
        return {
            "modelo": "349",
            "impuesto": "IVA - Operaciones intracomunitarias",
            "ejercicio": self.ejercicio,
            "periodo": self.periodo,
            "nif_presentador": self.nif_presentador,
            "casillas": {
                "num_operaciones": self.num_operaciones,
                "total_base_centimos": self.total_base_centimos,
                "total_base_euros": _euros(self.total_base_centimos),
                "total_iva_centimos": self.total_iva_centimos,
                "total_iva_euros": _euros(self.total_iva_centimos),
            },
            "operaciones": [
                {
                    "pais_contraparte": o.pais_contraparte,
                    "contraparte_id": o.contraparte_id,
                    "monto_base_centimos": o.monto_base_centimos,
                    "monto_base_euros": _euros(o.monto_base_centimos),
                    "iva_centimos": o.iva_centimos,
                    "iva_euros": _euros(o.iva_centimos),
                }
                for o in self.operaciones
            ],
            "fecha_generacion": datetime.utcnow().isoformat(),
            "nota": (
                "Calculo basado en asientos PGC (IVA_INTRA). "
                "No es declaracion oficial AEAT."
            ),
        }


@dataclass
class Modelo190AEAT:
    """Modelo 190 — Resumen anual de retenciones, formato AEAT."""

    ejercicio: int
    nif_presentador: str
    retenciones_trabajadores_anuales_centimos: int = 0
    retenciones_profesionales_anuales_centimos: int = 0
    retenciones_proveedores_anuales_centimos: int = 0
    otras_retenciones_anuales_centimos: int = 0

    @property
    def total_anual_centimos(self) -> int:
        return (
            self.retenciones_trabajadores_anuales_centimos
            + self.retenciones_profesionales_anuales_centimos
            + self.retenciones_proveedores_anuales_centimos
            + self.otras_retenciones_anuales_centimos
        )

    def a_dict(self) -> dict:
        return {
            "modelo": "190",
            "impuesto": "IRPF - Resumen anual de retenciones",
            "ejercicio": self.ejercicio,
            "nif_presentador": self.nif_presentador,
            "casillas": {
                "retenciones_trabajadores_centimos": self.retenciones_trabajadores_anuales_centimos,
                "retenciones_trabajadores_euros": _euros(self.retenciones_trabajadores_anuales_centimos),
                "retenciones_profesionales_centimos": self.retenciones_profesionales_anuales_centimos,
                "retenciones_profesionales_euros": _euros(self.retenciones_profesionales_anuales_centimos),
                "retenciones_proveedores_centimos": self.retenciones_proveedores_anuales_centimos,
                "retenciones_proveedores_euros": _euros(self.retenciones_proveedores_anuales_centimos),
                "otras_retenciones_centimos": self.otras_retenciones_anuales_centimos,
                "otras_retenciones_euros": _euros(self.otras_retenciones_anuales_centimos),
                "total_anual_centimos": self.total_anual_centimos,
                "total_anual_euros": _euros(self.total_anual_centimos),
            },
            "fecha_generacion": datetime.utcnow().isoformat(),
            "nota": "Resumen anual agregado de modelos 111 del ejercicio.",
        }


@dataclass
class SalidaFiscalAEAT:
    """Conjunto completo de modelos AEAT para un ejercicio."""

    ejercicio: int
    nif_presentador: str
    modelo_303: Optional[Modelo303AEAT] = None
    modelo_200: Optional[Modelo200AEAT] = None
    modelo_111: Optional[Modelo111AEAT] = None
    modelo_349: Optional[Modelo349AEAT] = None
    modelo_190: Optional[Modelo190AEAT] = None

    def a_dict(self) -> dict:
        modelos: dict[str, dict] = {}
        if self.modelo_303 is not None:
            modelos["303"] = self.modelo_303.a_dict()
        if self.modelo_200 is not None:
            modelos["200"] = self.modelo_200.a_dict()
        if self.modelo_111 is not None:
            modelos["111"] = self.modelo_111.a_dict()
        if self.modelo_349 is not None:
            modelos["349"] = self.modelo_349.a_dict()
        if self.modelo_190 is not None:
            modelos["190"] = self.modelo_190.a_dict()
        return {
            "ejercicio": self.ejercicio,
            "nif_presentador": self.nif_presentador,
            "fecha_generacion": datetime.utcnow().isoformat(),
            "modelos": modelos,
            "nota": (
                "Calculos basados en asientos PGC de rizoma4. "
                "No son declaraciones oficiales AEAT sin validacion fiscal "
                "competente. Presentacion telematica requiere certificado "
                "digital y canal AEAT."
            ),
        }
