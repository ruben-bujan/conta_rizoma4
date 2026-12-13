# -*- coding: utf-8 -*-
"""Validación de competencia antes de delegar en attestia.

Implementa la matriz de competencias aprobada en
`gobernanza/acta_aprobacion_matriz_competencias.md` (2026-11-26) como una
función pura, sin depender del núcleo de dominio, para que pueda reutilizarse
desde los clientes attestia de conta-rizoma4 y rizoma4 antes de llamar a
`attestia /firmar`.

La operación de firma en attestia requiere competencia de `FIRMA_ATTESTIA`.
Según la matriz aprobada, los roles con umbral jerárquico para operaciones de
contabilización/firma son `JEFE_CONTABILIDAD` (asiento diario, decisión,
representación, rectificación) y `SUBDIRECTOR` (cierre/reapertura). `ADMIN`
no se usa como umbral de competencias contables.
"""

from __future__ import annotations

from dataclasses import dataclass


class CompetenciaInsuficienteError(Exception):
    """El operario no tiene competencia para la operación solicitada."""


# Rol mínimo requerido por competencia, según la matriz aprobada.
# Los valores son umbrales jerárquicos: un rol igual o superior puede ejecutar.
_ROL_MINIMO_POR_COMPETENCIA: dict[str, str] = {
    "FIRMA_ATTESTIA": "JEFE_CONTABILIDAD",
    "ASIENTO_DIARIO": "JEFE_CONTABILIDAD",
    "DECISION": "JEFE_CONTABILIDAD",
    "REPRESENTACION": "JEFE_CONTABILIDAD",
    "RECTIFICACION": "JEFE_CONTABILIDAD",
    "CIERRE_EJERCICIO": "SUBDIRECTOR",
    "REAPERTURA_EJERCICIO": "SUBDIRECTOR",
    "REGISTRO_NO_ASIENTO": "JEFE_CONTABILIDAD",
    "MODO_EXTRAORDINARIO_CRITICO": "DIRECTOR",
    "MODO_EXTRAORDINARIO_NOCRITICO": "SUBDIRECTOR",
    "INTERVENCION_ADMIN": "JEFE_CONTABILIDAD",
    "INFORME_ADMIN": "JEFE_CONTABILIDAD",
    "REMISION_INVESTIGACION": "JEFE_CONTABILIDAD",
    "ALERTA_CRITICIDAD": "DIRECTOR",
}

# Jerarquía de roles (de menor a mayor autoridad).
_JERARQUIA_ROL: list[str] = [
    "AUXILIAR",
    "JEFE_CONTABILIDAD",
    "SUBDIRECTOR",
    "DIRECTOR",
    "ADMIN",
]


def indice_rol(rol: str | None) -> int:
    """Devuelve el índice jerárquico de un rol (-1 si desconocido)."""
    if rol is None:
        return -1
    try:
        return _JERARQUIA_ROL.index(rol)
    except ValueError:
        return -1


def puede_ejecutar(rol_actor: str | None, rol_minimo: str) -> bool:
    """Devuelve True si `rol_actor` cumple o supera `rol_minimo`."""
    return indice_rol(rol_actor) >= indice_rol(rol_minimo)


def validar_competencia(
    rol_operario: str | None,
    competencia: str,
    alcance: str | None = None,
) -> None:
    """Valida que el operario tenga competencia para `competencia`.

    Lanza `CompetenciaInsuficienteError` si no la tiene. `alcance` se
    registra a efectos de auditoría pero no restringe en esta implementación
    pura (el alcance vigente se controla en el núcleo de dominio).
    """
    rol_minimo = _ROL_MINIMO_POR_COMPETENCIA.get(competencia)
    if rol_minimo is None:
        raise CompetenciaInsuficienteError(
            f"Competencia no registrada en la matriz: {competencia}"
        )
    if not puede_ejecutar(rol_operario, rol_minimo):
        raise CompetenciaInsuficienteError(
            f"El operario con rol '{rol_operario}' no tiene competencia para "
            f"'{competencia}' (se requiere '{rol_minimo}' o superior)"
            + (f" en alcance '{alcance}'" if alcance else "")
        )


@dataclass
class ResultadoCompetencia:
    valida: bool
    competencia: str
    rol_operario: str | None
    rol_requerido: str | None
    motivo: str | None = None


def validar_competencia_resultado(
    rol_operario: str | None,
    competencia: str,
    alcance: str | None = None,
) -> ResultadoCompetencia:
    """Igual que `validar_competencia` pero devuelve un resultado en vez de lanzar."""
    try:
        validar_competencia(rol_operario, competencia, alcance)
        return ResultadoCompetencia(
            valida=True,
            competencia=competencia,
            rol_operario=rol_operario,
            rol_requerido=_ROL_MINIMO_POR_COMPETENCIA.get(competencia),
        )
    except CompetenciaInsuficienteError as exc:
        return ResultadoCompetencia(
            valida=False,
            competencia=competencia,
            rol_operario=rol_operario,
            rol_requerido=_ROL_MINIMO_POR_COMPETENCIA.get(competencia),
            motivo=str(exc),
        )
