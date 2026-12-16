# -*- coding: utf-8 -*-
"""Capa operativa de conta-rizoma4."""

from .asiento import (
    GENESIS,
    calcular_hash,
    calcular_huella,
)
from .parrafo_pgc import (
    buscar_parrafo_pgc,
    buscar_parrafos_por_cuenta,
)
from .mapeo_abcd import (
    CUENTA_FALLBACK,
    REGLAS_DEFAULT,
    SugerenciaCuenta,
    sugerir_cuenta_pgc,
)
from .justificacion_interna import (
    JustificacionInterna,
    crear_justificacion_interna,
    guardar_justificacion_interna,
)

__all__ = [
    "GENESIS", "calcular_hash", "calcular_huella",
    "buscar_parrafo_pgc", "buscar_parrafos_por_cuenta",
    "CUENTA_FALLBACK", "REGLAS_DEFAULT", "SugerenciaCuenta",
    "sugerir_cuenta_pgc",
    "JustificacionInterna", "crear_justificacion_interna",
    "guardar_justificacion_interna",
]