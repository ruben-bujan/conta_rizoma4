# -*- coding: utf-8 -*-
"""
Motor de programación por camino crítico (CPM/PERT).
====================================================

Calcula fechas temprano/tardío, holguras totales y libres, e identifica
el camino crítico de una red de actividades con prelaciones.

Implementa:
  - Pase adelante (forward pass): Early Start (ES) y Early Finish (EF)
  - Pase atrás (backward pass): Late Start (LS) y Late Finish (LF)
  - Holgura total (total float) y holgura libre (free float)
  - Detección de ciclos en el grafo de dependencias
  - Identificación de actividades críticas (holgura total = 0)
"""

from __future__ import annotations

from collections import deque
from datetime import date, datetime, timedelta
from decimal import Decimal
from typing import Optional

from ..entidades.programacion import (
    ActividadProgramada,
    PrecedenciaActividad,
    Hito,
    ResultadoCalculoCPM,
    ResultadoCPM,
    EstadoActividad,
    TipoPrelacion,
    UnidadDuracion,
)
from ..excepciones import ErrorDominio


class ErrorProgramacion(ErrorDominio):
    """Error específico del módulo de programación CPM."""


def _sumar_duracion(fecha: date, duracion_dias: int) -> date:
    """Suma días naturales a una fecha."""
    return fecha + timedelta(days=duracion_dias)


def _duracion_en_dias(actividad: ActividadProgramada) -> int:
    """Devuelve la duración en días para cálculos CPM."""
    if actividad.duracion_horas is None:
        return 0
    if actividad.duracion_unidad == UnidadDuracion.HORAS:
        return max(1, round(actividad.duracion_horas / 8))
    if actividad.duracion_unidad == UnidadDuracion.DIAS:
        return actividad.duracion_horas
    if actividad.duracion_unidad == UnidadDuracion.MESES:
        return actividad.duracion_horas * 30
    # FECHA_A_FECHA: si hay fechas planificadas, usar la diferencia
    if actividad.fecha_inicio_plan and actividad.fecha_fin_plan:
        return max(0, (actividad.fecha_fin_plan - actividad.fecha_inicio_plan).days)
    return 0


def _detectar_ciclos(
    actividades: dict[str, ActividadProgramada],
    precedencias: list[PrecedenciaActividad],
) -> list[list[str]]:
    """Detecta ciclos en el grafo de dependencias usando DFS."""
    # Construir lista de adyacencia (origen -> destinos)
    adyacencia: dict[str, list[str]] = {aid: [] for aid in actividades}
    for p in precedencias:
        if p.actividad_origen_id in adyacencia:
            adyacencia[p.actividad_origen_id].append(p.actividad_destino_id)

    ciclos: list[list[str]] = []
    BLANCO, GRIS, NEGRO = 0, 1, 2
    color = {aid: BLANCO for aid in actividades}
    pila: list[str] = []

    def dfs(nodo: str) -> None:
        color[nodo] = GRIS
        pila.append(nodo)
        for vecino in adyacencia.get(nodo, []):
            if vecino not in actividades:
                continue
            if color[vecino] == GRIS:
                # Se encontró un ciclo
                ciclo_inicio = pila.index(vecino)
                ciclos.append(pila[ciclo_inicio:] + [vecino])
            elif color[vecino] == BLANCO:
                dfs(vecino)
        pila.pop()
        color[nodo] = NEGRO

    for nodo in actividades:
        if color[nodo] == BLANCO:
            dfs(nodo)

    return ciclos


def calcular_cpm(
    actividades: list[ActividadProgramada],
    precedencias: list[PrecedenciaActividad],
    fecha_inicio_proyecto: Optional[date] = None,
) -> ResultadoCalculoCPM:
    """
    Calcula el camino crítico de una red de actividades.

    Args:
        actividades: lista de actividades programadas con sus duraciones.
        precedencias: lista de dependencias entre actividades.
        fecha_inicio_proyecto: fecha de inicio del proyecto (se usa si alguna
            actividad no tiene fecha_inicio_plan).

    Returns:
        ResultadoCalculoCPM con ES, EF, LS, LF, holguras y actividades críticas.

    Raises:
        ErrorProgramacion si se detectan ciclos o actividades faltantes.
    """
    if not actividades:
        return ResultadoCalculoCPM(
            actividades=[],
            actividades_criticas=[],
            duracion_total_proyecto_horas=0,
            fecha_fin_proyecto_temprano=None,
            ciclos_detectados=[],
            calculado_en=datetime.now(),
        )

    # Indexar actividades por ID
    act_map: dict[str, ActividadProgramada] = {a.actividad_id: a for a in actividades}

    # Validar que todas las referencias de precedencia existan
    for p in precedencias:
        if p.actividad_origen_id not in act_map:
            raise ErrorProgramacion(
                f"Actividad origen no encontrada: {p.actividad_origen_id}"
            )
        if p.actividad_destino_id not in act_map:
            raise ErrorProgramacion(
                f"Actividad destino no encontrada: {p.actividad_destino_id}"
            )

    # Detectar ciclos
    ciclos = _detectar_ciclos(act_map, precedencias)
    if ciclos:
        raise ErrorProgramacion(
            f"Se detectaron {len(ciclos)} ciclo(s) en la red de precedencias: "
            + "; ".join(" -> ".join(c) for c in ciclos)
        )

    # Construir listas de adyacencia (sucesores y predecesores)
    sucesores: dict[str, list[PrecedenciaActividad]] = {
        aid: [] for aid in act_map
    }
    predecesores: dict[str, list[PrecedenciaActividad]] = {
        aid: [] for aid in act_map
    }
    for p in precedencias:
        sucesores[p.actividad_origen_id].append(p)
        predecesores[p.actividad_destino_id].append(p)

    # Fecha de inicio del proyecto: la más temprana de las actividades sin predecesores
    # o la fecha indicada
    if fecha_inicio_proyecto is None:
        actividades_inicio = [
            aid for aid, preds in predecesores.items() if not preds
        ]
        if actividades_inicio:
            fecha_inicio_proyecto = min(
                (
                    act_map[aid].fecha_inicio_plan
                    for aid in actividades_inicio
                    if act_map[aid].fecha_inicio_plan is not None
                ),
                default=date.today(),
            )
        else:
            fecha_inicio_proyecto = date.today()

    # =========================================================================
    # PASE ADELANTE (forward pass): ES y EF
    # =========================================================================
    # Orden topológico usando Kahn
    grado_entrada: dict[str, int] = {aid: 0 for aid in act_map}
    for p in precedencias:
        grado_entrada[p.actividad_destino_id] += 1

    cola = deque([aid for aid, g in grado_entrada.items() if g == 0])
    orden_topologico: list[str] = []

    # Inicializar ES/EF
    es: dict[str, date] = {}
    ef: dict[str, date] = {}

    while cola:
        nodo = cola.popleft()
        orden_topologico.append(nodo)
        act = act_map[nodo]

        # ES: si no tiene predecesores, usa fecha_inicio_proyecto si se indica,
        #    o fecha_inicio_plan, o fecha de hoy
        if not predecesores[nodo]:
            es[nodo] = fecha_inicio_proyecto or act.fecha_inicio_plan or date.today()
        else:
            # ES = max(EF de todos los predecesores + sus retardos según tipo)
            candidatos_es: list[date] = []
            for p in predecesores[nodo]:
                ef_pred = ef[p.actividad_origen_id]
                if p.tipo_prelacion == TipoPrelacion.FS:
                    # FS: destino empieza al día siguiente de que origen termine (+1 día)
                    cand = _sumar_duracion(ef_pred, p.retardo_horas // 8 + 1)
                elif p.tipo_prelacion == TipoPrelacion.SS:
                    # SS: destino empieza cuando origen empieza + retardo
                    cand = _sumar_duracion(es[p.actividad_origen_id], p.retardo_horas // 8)
                elif p.tipo_prelacion == TipoPrelacion.FF:
                    # FF: destino termina cuando origen termina; ES = EF_origen - duracion_destino + retardo
                    dur_dest = _duracion_en_dias(act)
                    cand = _sumar_duracion(
                        ef_pred, p.retardo_horas // 8 - dur_dest
                    )
                elif p.tipo_prelacion == TipoPrelacion.SF:
                    # SF: destino termina cuando origen empieza; ES = ES_origen - duracion_destino + retardo
                    dur_dest = _duracion_en_dias(act)
                    cand = _sumar_duracion(
                        es[p.actividad_origen_id], p.retardo_horas // 8 - dur_dest
                    )
                else:
                    cand = _sumar_duracion(ef_pred, p.retardo_horas // 8)
                # Aplicar superposición si es > 0 y tipo FS/SS
                if p.porcentaje_superposicion > 0 and p.tipo_prelacion in (
                    TipoPrelacion.FS,
                    TipoPrelacion.SS,
                ):
                    dur_dest = _duracion_en_dias(act)
                    solapamiento = max(1, round(dur_dest * p.porcentaje_superposicion / 100))
                    cand = _sumar_duracion(cand, -solapamiento)
                candidatos_es.append(cand)
            es[nodo] = max(candidatos_es) if candidatos_es else fecha_inicio_proyecto

        # EF = ES + duración (el día de inicio cuenta como día 1, por lo que
        # se resta 1 para obtener el último día de trabajo)
        dur_dias = _duracion_en_dias(act)
        ef[nodo] = _sumar_duracion(es[nodo], max(0, dur_dias - 1))

        for suc in sucesores[nodo]:
            grado_entrada[suc.actividad_destino_id] -= 1
            if grado_entrada[suc.actividad_destino_id] == 0:
                cola.append(suc.actividad_destino_id)

    if len(orden_topologico) != len(act_map):
        raise ErrorProgramacion("No se pudo resolver el orden topológico (ciclo detectado)")

    # =========================================================================
    # PASE ATRÁS (backward pass): LF y LS
    # =========================================================================
    # Fecha límite del proyecto: el EF más tarde de todas las actividades sin sucesores
    actividades_fin = [
        aid for aid, sucs in sucesores.items() if not sucs
    ]
    if actividades_fin:
        fecha_limite_proyecto = max(ef[aid] for aid in actividades_fin)
    else:
        fecha_limite_proyecto = max(ef.values())

    lf: dict[str, date] = {}
    ls: dict[str, date] = {}

    for nodo in reversed(orden_topologico):
        act = act_map[nodo]
        if not sucesores[nodo]:
            # Actividad final: LF = fecha límite del proyecto (o fecha_fin_plan si es posterior)
            lf[nodo] = max(
                fecha_limite_proyecto,
                act.fecha_fin_plan or fecha_limite_proyecto,
            )
        else:
            # LF = min(LS de todos los sucesores - retardo)
            candidatos_lf: list[date] = []
            for p in sucesores[nodo]:
                ls_suc = ls[p.actividad_destino_id]
                if p.tipo_prelacion == TipoPrelacion.FS:
                    # FS: origen termina el día antes de que destino empiece (-1 día)
                    cand = ls_suc - timedelta(days=p.retardo_horas // 8 + 1)
                elif p.tipo_prelacion == TipoPrelacion.SS:
                    cand = ls_suc - timedelta(days=p.retardo_horas // 8)
                elif p.tipo_prelacion == TipoPrelacion.FF:
                    cand = ls_suc - timedelta(days=p.retardo_horas // 8)
                elif p.tipo_prelacion == TipoPrelacion.SF:
                    cand = ls_suc - timedelta(days=p.retardo_horas // 8)
                else:
                    cand = ls_suc - timedelta(days=p.retardo_horas // 8)
                candidatos_lf.append(cand)
            lf[nodo] = min(candidatos_lf) if candidatos_lf else fecha_limite_proyecto

        # LS = LF - duración (el día de inicio cuenta como día 1)
        dur_dias = _duracion_en_dias(act)
        ls[nodo] = lf[nodo] - timedelta(days=max(0, dur_dias - 1))

    # =========================================================================
    # HOLGURAS Y CAMINO CRÍTICO
    # =========================================================================
    resultados: list[ResultadoCPM] = []
    actividades_criticas: list[str] = []
    duracion_total_horas = 0

    for nodo in orden_topologico:
        act = act_map[nodo]
        holgura_total = (lf[nodo] - ef[nodo]).days * 8  # en horas (aprox 8h/día)
        # Holgura libre: min(ES de sucesores) - EF de esta - retardo
        if sucesores[nodo]:
            min_es_suc = min(es[suc.actividad_destino_id] for suc in sucesores[nodo])
            # Para FS simple: holgura_libre = min_ES_suc - EF
            holgura_libre = (min_es_suc - ef[nodo]).days * 8
            if holgura_libre < 0:
                holgura_libre = 0
        else:
            holgura_libre = holgura_total

        es_critico = holgura_total == 0
        if es_critico:
            actividades_criticas.append(nodo)

        duracion_total_horas += act.duracion_horas or 0

        resultados.append(
            ResultadoCPM(
                actividad_id=nodo,
                es_critico=es_critico,
                holgura_total_horas=holgura_total,
                holgura_libre_horas=holgura_libre,
                fecha_inicio_temprano=es[nodo],
                fecha_fin_temprano=ef[nodo],
                fecha_inicio_tardio=ls[nodo],
                fecha_fin_tardia=lf[nodo],
            )
        )

    # Actualizar las entidades de actividad con los valores calculados
    for nodo in orden_topologico:
        act = act_map[nodo]
        res = next(r for r in resultados if r.actividad_id == nodo)
        act.es_critico = res.es_critico
        act.holgura_total = res.holgura_total_horas
        act.holgura_libre = res.holgura_libre_horas
        act.fecha_inicio_temprano = res.fecha_inicio_temprano
        act.fecha_fin_temprano = res.fecha_fin_temprano
        act.fecha_inicio_tardio = res.fecha_inicio_tardio
        act.fecha_fin_tardia = res.fecha_fin_tardia

    return ResultadoCalculoCPM(
        actividades=resultados,
        actividades_criticas=actividades_criticas,
        duracion_total_proyecto_horas=duracion_total_horas,
        fecha_fin_proyecto_temprano=fecha_limite_proyecto,
        ciclos_detectados=[],
        calculado_en=datetime.now(),
    )
