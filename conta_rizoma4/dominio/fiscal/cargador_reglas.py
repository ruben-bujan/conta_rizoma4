# -*- coding: utf-8 -*-
"""
Cargador de reglas fiscales desde archivo de configuración externo.
=====================================================================

Permite al responsable contable cargar su catálogo oficial de reglas fiscales
(IVA, IS, IRPF, etc.) desde un archivo JSON o YAML sin modificar código.

Las reglas se registran en `RegistroFiscalMemoria` con vigencia efectiva y
fuente de referencia. El cargador no valida la corrección fiscal de las
reglas; eso corresponde al responsable contable que aprueba el archivo.

Formato JSON esperado:

{
  "reglas": [
    {
      "regla_id": "IVA-21-GENERAL-2026",
      "impuesto": "IVA",
      "clave": "IVA-21-GENERAL",
      "jurisdiccion": "ES",
      "version": "1.0",
      "vigente_desde": "2026-01-01",
      "vigente_hasta": null,
      "parametros": [["tipo_pct", "21"]],
      "fuente_referencia": "Ley 37/1992, art. 88",
      "reemplaza_regla_id": null
    },
    ...
  ],
  "registrada_en": "2026-12-12T09:00:00Z"
}
"""

from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from .versionado import (
    ReglaFiscal,
    RegistroFiscalMemoria,
    ErrorReglaFiscal,
)


def _parse_fecha(valor: str) -> datetime:
    """Parsea una fecha ISO-8601 a datetime (UTC si no tiene zona)."""
    if valor.endswith("Z"):
        valor = valor[:-1] + "+00:00"
    dt = datetime.fromisoformat(valor)
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)
    return dt


def _parse_fecha_solo(valor: str | None):
    """Parsea una fecha solo (YYYY-MM-DD) o retorna None."""
    if valor is None:
        return None
    from datetime import date
    return date.fromisoformat(valor)


def cargar_reglas_desde_json(
    ruta_archivo: str | Path,
    registro: RegistroFiscalMemoria,
) -> list[ReglaFiscal]:
    """
    Carga reglas fiscales desde un archivo JSON y las registra en el registro.

    Args:
        ruta_archivo: Ruta al archivo JSON con las reglas fiscales.
        registro: RegistroFiscalMemoria donde registrar las reglas.

    Returns:
        Lista de reglas registradas.

    Raises:
        ErrorReglaFiscal: Si el archivo tiene formato inválido o una regla
            ya existe en el registro.
    """
    ruta = Path(ruta_archivo)
    if not ruta.exists():
        raise ErrorReglaFiscal(f"Archivo de reglas no encontrado: {ruta}")

    datos = json.loads(ruta.read_text(encoding="utf-8"))

    reglas_raw = datos.get("reglas")
    if not isinstance(reglas_raw, list) or not reglas_raw:
        raise ErrorReglaFiscal("El archivo debe contener una lista 'reglas' no vacía")

    registrada_en_raw = datos.get("registrada_en")
    if registrada_en_raw is None:
        registrada_en = datetime.now(timezone.utc)
    else:
        registrada_en = _parse_fecha(registrada_en_raw)

    reglas_registradas: list[ReglaFiscal] = []

    for idx, regla_raw in enumerate(reglas_raw):
        regla_id = regla_raw.get("regla_id")
        impuesto = regla_raw.get("impuesto")
        clave = regla_raw.get("clave")
        jurisdiccion = regla_raw.get("jurisdiccion")
        version = regla_raw.get("version")
        vigente_desde_raw = regla_raw.get("vigente_desde")
        vigente_hasta_raw = regla_raw.get("vigente_hasta")
        parametros_raw = regla_raw.get("parametros", [])
        fuente_referencia = regla_raw.get("fuente_referencia", "")
        reemplaza_regla_id = regla_raw.get("reemplaza_regla_id")

        if not all([regla_id, impuesto, clave, jurisdiccion, version]):
            raise ErrorReglaFiscal(
                f"Regla #{idx}: faltan campos obligatorios (regla_id, impuesto, clave, jurisdiccion, version)"
            )
        if vigente_desde_raw is None:
            raise ErrorReglaFiscal(f"Regla #{regla_id}: vigente_desde es obligatorio")

        vigente_desde = _parse_fecha_solo(vigente_desde_raw)
        vigente_hasta = _parse_fecha_solo(vigente_hasta_raw)

        if not isinstance(parametros_raw, list):
            raise ErrorReglaFiscal(
                f"Regla #{regla_id}: parametros debe ser una lista de pares [nombre, valor]"
            )
        parametros = tuple(
            (str(p[0]), str(p[1])) for p in parametros_raw if len(p) == 2
        )

        regla = ReglaFiscal(
            regla_id=regla_id,
            impuesto=impuesto,
            clave=clave,
            jurisdiccion=jurisdiccion,
            version=version,
            vigente_desde=vigente_desde,
            registrada_en=registrada_en,
            parametros=parametros,
            fuente_referencia=fuente_referencia,
            vigente_hasta=vigente_hasta,
            reemplaza_regla_id=reemplaza_regla_id,
        )

        registro.registrar(regla)
        reglas_registradas.append(regla)

    return reglas_registradas


def reglas_desde_json_para_memoria(
    ruta_archivo: str | Path,
) -> RegistroFiscalMemoria:
    """
    Crea un RegistroFiscalMemoria nuevo cargado con las reglas de un archivo JSON.

    Útil para inicializar el registro fiscal al arrancar la aplicación.
    """
    registro = RegistroFiscalMemoria()
    cargar_reglas_desde_json(ruta_archivo, registro)
    return registro


# Plantilla de reglas fiscales (NO OFICIAL, solo plantilla para el responsable)
PLANTILLA_REGLAS_FISCALES: dict[str, Any] = {
    "registrada_en": "2026-12-12T09:00:00Z",
    "reglas": [
        {
            "regla_id": "IVA-21-GENERAL-2026",
            "impuesto": "IVA",
            "clave": "IVA-21-GENERAL",
            "jurisdiccion": "ES",
            "version": "1.0",
            "vigente_desde": "2026-01-01",
            "vigente_hasta": None,
            "parametros": [["tipo_pct", "21"]],
            "fuente_referencia": "Ley 37/1992, art. 88",
            "reemplaza_regla_id": None,
        },
        {
            "regla_id": "IVA-10-REDUCCIDO-2026",
            "impuesto": "IVA",
            "clave": "IVA-10-REDUCCIDO",
            "jurisdiccion": "ES",
            "version": "1.0",
            "vigente_desde": "2026-01-01",
            "vigente_hasta": None,
            "parametros": [["tipo_pct", "10"]],
            "fuente_referencia": "Ley 37/1992, art. 91",
            "reemplaza_regla_id": None,
        },
        {
            "regla_id": "IVA-4-SUPERREDUCCIDO-2026",
            "impuesto": "IVA",
            "clave": "IVA-4-SUPERREDUCCIDO",
            "jurisdiccion": "ES",
            "version": "1.0",
            "vigente_desde": "2026-01-01",
            "vigente_hasta": None,
            "parametros": [["tipo_pct", "4"]],
            "fuente_referencia": "Ley 37/1992, art. 90",
            "reemplaza_regla_id": None,
        },
        {
            "regla_id": "IS-25-GENERAL-2026",
            "impuesto": "IS",
            "clave": "IS-25-GENERAL",
            "jurisdiccion": "ES",
            "version": "1.0",
            "vigente_desde": "2026-01-01",
            "vigente_hasta": None,
            "parametros": [["tipo_pct", "25"]],
            "fuente_referencia": "Ley 27/2014, art. 29",
            "reemplaza_regla_id": None,
        },
        {
            "regla_id": "IS-15-PYMES-2026",
            "impuesto": "IS",
            "clave": "IS-15-PYMES",
            "jurisdiccion": "ES",
            "version": "1.0",
            "vigente_desde": "2026-01-01",
            "vigente_hasta": None,
            "parametros": [["tipo_pct", "15"]],
            "fuente_referencia": "Ley 27/2014, art. 108",
            "reemplaza_regla_id": None,
        },
        {
            "regla_id": "IRPF-19-RETENCION-2026",
            "impuesto": "IRPF",
            "clave": "IRPF-19-RETENCION",
            "jurisdiccion": "ES",
            "version": "1.0",
            "vigente_desde": "2026-01-01",
            "vigente_hasta": None,
            "parametros": [["tipo_pct", "19"]],
            "fuente_referencia": "Ley 35/2006, art. 82",
            "reemplaza_regla_id": None,
        },
    ],
}
