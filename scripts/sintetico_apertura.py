# -*- coding: utf-8 -*-
"""Datos sintéticos: asiento de apertura ejercicio constructora infraestructuras."""
from __future__ import annotations

ASIENTO_APERTURA = {
    "empresa_id": "ficticia_1",
    "fecha": "2026-01-01",
    "concepto": "Asiento de apertura ejercicio 2026 - constructora infraestructuras",
    "lineas": [
        {"cuenta_pgc": "210", "debe": 500000000, "haber": 0, "concepto_linea": "Inmovilizado material - maquinaria obra"},
        {"cuenta_pgc": "430", "debe": 300000000, "haber": 0, "concepto_linea": "Clientes - certificación nº11 pendiente"},
        {"cuenta_pgc": "572", "debe": 100000000, "haber": 0, "concepto_linea": "Bancos - cuenta obra"},
        {"cuenta_pgc": "100", "debe": 0, "haber": 900000000, "concepto_linea": "Capital social"},
    ],
    "metadatos": {"origen": "sintetico", "ejercicio": 2026},
}

RECLAMACION_01_12 = {
    "empresa_id": "ficticia_1",
    "fecha": "2025-12-01",
    "concepto": "Reclamación por retrasos indebidos en certificación nº11",
    "importe_reclamado": 5000000,
    "estado": "POTENCIAL",
    "metadatos": {"tipo": "reclamacion_administrativa", "certificacion": 11},
}

if __name__ == "__main__":
    import json
    print(json.dumps({"apertura": ASIENTO_APERTURA, "reclamacion": RECLAMACION_01_12}, indent=2, ensure_ascii=False))
