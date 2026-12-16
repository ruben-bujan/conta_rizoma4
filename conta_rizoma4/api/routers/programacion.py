# -*- coding: utf-8 -*-
"""Endpoints de programación por camino crítico (CPM/PERT) con rizomatización."""
from __future__ import annotations

from datetime import date, datetime
from decimal import Decimal
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel

from ...custodia.modelo import (
    ActividadProgramadaCustodia, PrecedenciaActividadCustodia, HitoCustodia,
    Medicion, Certificado,
)
from ...custodia.repositorios import (
    RepositorioActividadProgramada, RepositorioPrecedenciaActividad, RepositorioHito,
    RepositorioMedicion, RepositorioCertificado,
)
from ...dominio.servicios.nucleo import NucleoEpistemicoContable
from ...dominio.servicios.programacion import calcular_cpm, ErrorProgramacion
from ...dominio.servicios.programacion_rizomatica import (
    registrar_actividad_programada,
    registrar_precedencia,
    registrar_hito,
    actualizar_fecha_real_actividad,
    vincular_certificado_con_actividad,
    cambiar_estado_epistemologico_actividad,
    obtener_estado_actividad,
)
from .auth import requerir_usuario, requerir_roles


router_programacion = APIRouter(prefix="/programacion", tags=["programacion"])


# ─── Actividad programada ──────────────────────────────────────────────────

class ActividadProgramadaIn(BaseModel):
    actividad_id: str
    nombre: str
    tipo_actividad: str = "servicio"
    subdominio_iae_codigo: str = "0"
    duracion_horas: int | None = None
    duracion_unidad: str = "DIAS"
    fecha_inicio_plan: date | None = None
    fecha_fin_plan: date | None = None
    fecha_inicio_real: date | None = None
    fecha_fin_real: date | None = None
    estado: str = "PROPUESTA"
    prioridad: int = 0
    observaciones: str | None = None


class ActividadProgramadaOut(BaseModel):
    actividad_id: str
    nombre: str
    tipo_actividad: str
    subdominio_iae_codigo: str
    duracion_horas: int | None = None
    duracion_unidad: str
    fecha_inicio_plan: date | None = None
    fecha_fin_plan: date | None = None
    fecha_inicio_real: date | None = None
    fecha_fin_real: date | None = None
    estado: str
    prioridad: int
    es_critico: bool
    holgura_total: int
    holgura_libre: int
    fecha_inicio_temprano: date | None = None
    fecha_fin_temprano: date | None = None
    fecha_inicio_tardio: date | None = None
    fecha_fin_tardia: date | None = None
    observaciones: str = ""
    estado_epistemologico: str | None = None


@router_programacion.post("/actividades", status_code=201)
def crear_actividad(
    entrada: ActividadProgramadaIn,
    usuario: dict = Depends(requerir_roles("admin")),
):
    actor_id = usuario.get("usuario_id")
    if not actor_id:
        raise HTTPException(status_code=403, detail="Usuario sin identificador en el token")

    ahora = datetime.now()

    # Crear en custodia
    actividad = ActividadProgramadaCustodia(
        actividad_id=entrada.actividad_id,
        nombre=entrada.nombre,
        tipo_actividad=entrada.tipo_actividad,
        subdominio_iae_codigo=entrada.subdominio_iae_codigo,
        duracion_horas=entrada.duracion_horas,
        duracion_unidad=entrada.duracion_unidad,
        fecha_inicio_plan=entrada.fecha_inicio_plan,
        fecha_fin_plan=entrada.fecha_fin_plan,
        fecha_inicio_real=entrada.fecha_inicio_real,
        fecha_fin_real=entrada.fecha_fin_real,
        estado=entrada.estado,
        prioridad=entrada.prioridad,
        observaciones=entrada.observaciones or "",
    )
    RepositorioActividadProgramada().crear(actividad)

    # Registrar en núcleo rizomático
    nucleo = NucleoEpistemicoContable()
    registrar_actividad_programada(
        nucleo=nucleo,
        actividad=ActividadProgramada(
            actividad_id=actividad.actividad_id,
            nombre=actividad.nombre,
            tipo_actividad=actividad.tipo_actividad,
            subdominio_iae_codigo=actividad.subdominio_iae_codigo,
            duracion_horas=actividad.duracion_horas,
            duracion_unidad=actividad.duracion_unidad,
            fecha_inicio_plan=actividad.fecha_inicio_plan,
            fecha_fin_plan=actividad.fecha_fin_plan,
            fecha_inicio_real=actividad.fecha_inicio_real,
            fecha_fin_real=actividad.fecha_fin_real,
            estado=actividad.estado,
            prioridad=actividad.prioridad,
        ),
        actor_id=actor_id,
        ahora=ahora,
    )

    return ActividadProgramadaOut(
        actividad_id=actividad.actividad_id,
        nombre=actividad.nombre,
        tipo_actividad=actividad.tipo_actividad,
        subdominio_iae_codigo=actividad.subdominio_iae_codigo,
        duracion_horas=actividad.duracion_horas,
        duracion_unidad=actividad.duracion_unidad,
        fecha_inicio_plan=actividad.fecha_inicio_plan,
        fecha_fin_plan=actividad.fecha_fin_plan,
        fecha_inicio_real=actividad.fecha_inicio_real,
        fecha_fin_real=actividad.fecha_fin_real,
        estado=actividad.estado,
        prioridad=actividad.prioridad,
        es_critico=actividad.es_critico,
        holgura_total=actividad.holgura_total,
        holgura_libre=actividad.holgura_libre,
        fecha_inicio_temprano=actividad.fecha_inicio_temprano,
        fecha_fin_temprano=actividad.fecha_fin_temprano,
        fecha_inicio_tardio=actividad.fecha_inicio_tardio,
        fecha_fin_tardia=actividad.fecha_fin_tardia,
        observaciones=actividad.observaciones,
        estado_epistemologico="DECLARADO",
    )


@router_programacion.get("/actividades")
def listar_actividades(
    estado: str | None = None,
    usuario: dict = Depends(requerir_usuario),
):
    return RepositorioActividadProgramada().listar(estado=estado)


@router_programacion.get("/actividades/{actividad_id}")
def obtener_actividad(
    actividad_id: str,
    usuario: dict = Depends(requerir_usuario),
):
    d = RepositorioActividadProgramada().obtener(actividad_id)
    if d is None:
        raise HTTPException(status_code=404, detail="Actividad programada no encontrada")

    # Obtener estado epistemológico del núcleo
    nucleo = NucleoEpistemicoContable()
    estado_epi = obtener_estado_actividad(nucleo, actividad_id)

    return {
        **d,
        "estado_epistemologico": estado_epi["estado_epistemologico"] if estado_epi else None,
        "relaciones": estado_epi["relaciones"] if estado_epi else {},
    }


@router_programacion.put("/actividades/{actividad_id}")
def actualizar_actividad(
    actividad_id: str,
    entrada: ActividadProgramadaIn,
    usuario: dict = Depends(requerir_roles("admin")),
):
    actor_id = usuario.get("usuario_id")
    if not actor_id:
        raise HTTPException(status_code=403, detail="Usuario sin identificador en el token")

    ahora = datetime.now()

    existente = RepositorioActividadProgramada().obtener(actividad_id)
    if existente is None:
        raise HTTPException(status_code=404, detail="Actividad programada no encontrada")

    actividad = ActividadProgramadaCustodia(
        actividad_id=actividad_id,
        nombre=entrada.nombre,
        tipo_actividad=entrada.tipo_actividad,
        subdominio_iae_codigo=entrada.subdominio_iae_codigo,
        duracion_horas=entrada.duracion_horas,
        duracion_unidad=entrada.duracion_unidad,
        fecha_inicio_plan=entrada.fecha_inicio_plan,
        fecha_fin_plan=entrada.fecha_fin_plan,
        fecha_inicio_real=entrada.fecha_inicio_real,
        fecha_fin_real=entrada.fecha_fin_real,
        estado=entrada.estado,
        prioridad=entrada.prioridad,
        es_critico=existente.get("es_critico", False),
        holgura_total=existente.get("holgura_total", 0),
        holgura_libre=existente.get("holgura_libre", 0),
        fecha_inicio_temprano=existente.get("fecha_inicio_temprano"),
        fecha_fin_temprano=existente.get("fecha_fin_temprano"),
        fecha_inicio_tardio=existente.get("fecha_inicio_tardio"),
        fecha_fin_tardia=existente.get("fecha_fin_tardia"),
        observaciones=entrada.observaciones or "",
    )
    RepositorioActividadProgramada().actualizar(actividad)

    # Actualizar en núcleo rizomático
    nucleo = NucleoEpistemicoContable()
    cambiar_estado_epistemologico_actividad(
        nucleo=nucleo,
        actividad_id=actividad_id,
        nuevo_estado=EstadoEpistemologico.DECLARADO,
        actor_id=actor_id,
        ahora=ahora,
        motivo=f"Actualización de actividad: {entrada.nombre}",
    )

    return ActividadProgramadaOut(
        actividad_id=actividad.actividad_id,
        nombre=actividad.nombre,
        tipo_actividad=actividad.tipo_actividad,
        subdominio_iae_codigo=actividad.subdominio_iae_codigo,
        duracion_horas=actividad.duracion_horas,
        duracion_unidad=actividad.duracion_unidad,
        fecha_inicio_plan=actividad.fecha_inicio_plan,
        fecha_fin_plan=actividad.fecha_fin_plan,
        fecha_inicio_real=actividad.fecha_inicio_real,
        fecha_fin_real=actividad.fecha_fin_real,
        estado=actividad.estado,
        prioridad=actividad.prioridad,
        es_critico=actividad.es_critico,
        holgura_total=actividad.holgura_total,
        holgura_libre=actividad.holgura_libre,
        fecha_inicio_temprano=actividad.fecha_inicio_temprano,
        fecha_fin_temprano=actividad.fecha_fin_temprano,
        fecha_inicio_tardio=actividad.fecha_inicio_tardio,
        fecha_fin_tardia=actividad.fecha_fin_tardia,
        observaciones=actividad.observaciones,
        estado_epistemologico="DECLARADO",
    )


# ─── Prelaciones ───────────────────────────────────────────────────────────

class PrecedenciaActividadIn(BaseModel):
    prelacion_id: str
    actividad_origen_id: str
    actividad_destino_id: str
    tipo_prelacion: str = "FS"
    retardo_horas: int = 0
    porcentaje_superposicion: int = 0
    obligatoria: bool = True


class PrecedenciaActividadOut(BaseModel):
    prelacion_id: str
    actividad_origen_id: str
    actividad_destino_id: str
    tipo_prelacion: str
    retardo_horas: int
    porcentaje_superposicion: int
    obligatoria: bool


@router_programacion.post("/prelaciones", status_code=201)
def crear_prelacion(
    entrada: PrecedenciaActividadIn,
    usuario: dict = Depends(requerir_roles("admin")),
):
    actor_id = usuario.get("usuario_id")
    if not actor_id:
        raise HTTPException(status_code=403, detail="Usuario sin identificador en el token")

    ahora = datetime.now()

    # Validar que ambas actividades existan
    for aid in (entrada.actividad_origen_id, entrada.actividad_destino_id):
        if RepositorioActividadProgramada().obtener(aid) is None:
            raise HTTPException(
                status_code=404, detail=f"Actividad programada no encontrada: {aid}"
            )

    prelacion = PrecedenciaActividadCustodia(
        prelacion_id=entrada.prelacion_id,
        actividad_origen_id=entrada.actividad_origen_id,
        actividad_destino_id=entrada.actividad_destino_id,
        tipo_prelacion=entrada.tipo_prelacion,
        retardo_horas=entrada.retardo_horas,
        porcentaje_superposicion=entrada.porcentaje_superposicion,
        obligatoria=entrada.obligatoria,
    )
    RepositorioPrecedenciaActividad().crear(prelacion)

    # Registrar relación en núcleo rizomático
    nucleo = NucleoEpistemicoContable()
    registrar_precedencia(
        nucleo=nucleo,
        precedencia=PrecedenciaActividad(
            prelacion_id=prelacion.prelacion_id,
            actividad_origen_id=prelacion.actividad_origen_id,
            actividad_destino_id=prelacion.actividad_destino_id,
            tipo_prelacion=prelacion.tipo_prelacion,
            retardo_horas=prelacion.retardo_horas,
            porcentaje_superposicion=prelacion.porcentaje_superposicion,
            obligatoria=prelacion.obligatoria,
        ),
        actor_id=actor_id,
        ahora=ahora,
    )

    return PrecedenciaActividadOut(
        prelacion_id=prelacion.prelacion_id,
        actividad_origen_id=prelacion.actividad_origen_id,
        actividad_destino_id=prelacion.actividad_destino_id,
        tipo_prelacion=prelacion.tipo_prelacion,
        retardo_horas=prelacion.retardo_horas,
        porcentaje_superposicion=prelacion.porcentaje_superposicion,
        obligatoria=prelacion.obligatoria,
    )


@router_programacion.get("/prelaciones")
def listar_prelaciones(
    actividad_id: str | None = None,
    usuario: dict = Depends(requerir_usuario),
):
    if actividad_id is None:
        # Devolver todas: listar actividades y luego sus prelaciones
        actividades = RepositorioActividadProgramada().listar()
        resultado = []
        for a in actividades:
            resultado.extend(
                RepositorioPrecedenciaActividad().listar_por_actividad(a["actividad_id"])
            )
        # Eliminar duplicados (cada prelación aparece dos veces, como origen y como destino)
        vistos = set()
        unico = []
        for p in resultado:
            if p["prelacion_id"] not in vistos:
                vistos.add(p["prelacion_id"])
                unico.append(p)
        return unico
    return RepositorioPrecedenciaActividad().listar_por_actividad(actividad_id)


@router_programacion.delete("/prelaciones/{prelacion_id}")
def eliminar_prelacion(
    prelacion_id: str,
    usuario: dict = Depends(requerir_roles("admin")),
):
    ok = RepositorioPrecedenciaActividad().eliminar(prelacion_id)
    if not ok:
        raise HTTPException(status_code=404, detail="Prelación no encontrada")
    return {"prelacion_id": prelacion_id, "eliminada": True}


# ─── Hitos ─────────────────────────────────────────────────────────────────

class HitoIn(BaseModel):
    hito_id: str
    nombre: str
    actividad_id: str | None = None
    tipo: str = "REVISION"
    fecha_planificada: date | None = None
    fecha_real: date | None = None
    critico: bool = False


class HitoOut(BaseModel):
    hito_id: str
    nombre: str
    actividad_id: str | None = None
    tipo: str
    fecha_planificada: date | None = None
    fecha_real: date | None = None
    critico: bool


@router_programacion.post("/hitos", status_code=201)
def crear_hito(
    entrada: HitoIn,
    usuario: dict = Depends(requerir_roles("admin")),
):
    actor_id = usuario.get("usuario_id")
    if not actor_id:
        raise HTTPException(status_code=403, detail="Usuario sin identificador en el token")

    ahora = datetime.now()

    if entrada.actividad_id is not None:
        if RepositorioActividadProgramada().obtener(entrada.actividad_id) is None:
            raise HTTPException(
                status_code=404, detail=f"Actividad programada no encontrada: {entrada.actividad_id}"
            )

    hito = HitoCustodia(
        hito_id=entrada.hito_id,
        nombre=entrada.nombre,
        actividad_id=entrada.actividad_id,
        tipo=entrada.tipo,
        fecha_planificada=entrada.fecha_planificada,
        fecha_real=entrada.fecha_real,
        critico=entrada.critico,
    )
    RepositorioHito().crear(hito)

    # Registrar en núcleo rizomático
    nucleo = NucleoEpistemicoContable()
    registrar_hito(
        nucleo=nucleo,
        hito=Hito(
            hito_id=hito.hito_id,
            nombre=hito.nombre,
            actividad_id=hito.actividad_id,
            tipo=hito.tipo,
            fecha_planificada=hito.fecha_planificada,
            fecha_real=hito.fecha_real,
            critico=hito.critico,
        ),
        actor_id=actor_id,
        ahora=ahora,
    )

    return HitoOut(
        hito_id=hito.hito_id,
        nombre=hito.nombre,
        actividad_id=hito.actividad_id,
        tipo=hito.tipo,
        fecha_planificada=hito.fecha_planificada,
        fecha_real=hito.fecha_real,
        critico=hito.critico,
    )


@router_programacion.get("/hitos")
def listar_hitos(
    actividad_id: str | None = None,
    usuario: dict = Depends(requerir_usuario),
):
    if actividad_id is not None:
        return RepositorioHito().listar_por_actividad(actividad_id)
    return RepositorioHito().listar()


# ─── Cálculo de camino crítico ────────────────────────────────────────────


class ResultadoCPMOut(BaseModel):
    actividades: list[dict]
    actividades_criticas: list[str]
    duracion_total_proyecto_horas: int
    fecha_fin_proyecto_temprano: date | None = None
    ciclos_detectados: list[list[str]]
    calculado_en: str


@router_programacion.post("/calcular-camino-critico", status_code=200)
def calcular_camino_critico(
    fecha_inicio_proyecto: date | None = None,
    usuario: dict = Depends(requerir_usuario),
):
    """
    Calcula el camino crítico de todas las actividades programadas.

    Ejecuta el pase adelante (ES/EF) y pase atrás (LS/LF), calcula
    holguras totales y libres, e identifica las actividades críticas.
    Actualiza los campos calculados en la base de datos.
    """
    actividades_d = RepositorioActividadProgramada().listar()
    if not actividades_d:
        return ResultadoCPMOut(
            actividades=[],
            actividades_criticas=[],
            duracion_total_proyecto_horas=0,
            fecha_fin_proyecto_temprano=None,
            ciclos_detectados=[],
            calculado_en="",
        )

    # Construir entidades de dominio desde custodia
    from ..dominio.entidades.programacion import (
        ActividadProgramada as ActDominio,
        PrecedenciaActividad as PrecDominio,
        UnidadDuracion,
    )

    actividades: list[ActDominio] = []
    for a in actividades_d:
        actividades.append(
            ActDominio(
                actividad_id=a["actividad_id"],
                nombre=a["nombre"],
                tipo_actividad=a["tipo_actividad"],
                subdominio_iae_codigo=a["subdominio_iae_codigo"],
                duracion_horas=a["duracion_horas"],
                duracion_unidad=a["duracion_unidad"],
                fecha_inicio_plan=a["fecha_inicio_plan"],
                fecha_fin_plan=a["fecha_fin_plan"],
                fecha_inicio_real=a["fecha_inicio_real"],
                fecha_fin_real=a["fecha_fin_real"],
                estado=a["estado"],
                prioridad=a["prioridad"] or 0,
            )
        )

    # Recopilar prelaciones (evitar duplicados)
    prelaciones: list[PrecDominio] = []
    vistos = set()
    for a in actividades:
        for p_d in RepositorioPrecedenciaActividad().listar_por_actividad(a.actividad_id):
            if p_d["prelacion_id"] not in vistos:
                vistos.add(p_d["prelacion_id"])
                prelaciones.append(
                    PrecDominio(
                        prelacion_id=p_d["prelacion_id"],
                        actividad_origen_id=p_d["actividad_origen_id"],
                        actividad_destino_id=p_d["actividad_destino_id"],
                        tipo_prelacion=p_d["tipo_prelacion"],
                        retardo_horas=p_d["retardo_horas"] or 0,
                        porcentaje_superposicion=p_d["porcentaje_superposicion"] or 0,
                        obligatoria=p_d["obligatoria"] if p_d["obligatoria"] is not None else True,
                    )
                )

    try:
        resultado = calcular_cpm(actividades, prelaciones, fecha_inicio_proyecto)
    except ErrorProgramacion as exc:
        raise HTTPException(status_code=400, detail=str(exc))

    # Persistir los valores calculados en cada actividad
    for res in resultado.actividades:
        act_d = RepositorioActividadProgramada().obtener(res.actividad_id)
        if act_d:
            act = ActividadProgramadaCustodia(
                actividad_id=res.actividad_id,
                nombre=act_d["nombre"],
                tipo_actividad=act_d["tipo_actividad"],
                subdominio_iae_codigo=act_d["subdominio_iae_codigo"],
                duracion_horas=act_d["duracion_horas"],
                duracion_unidad=act_d["duracion_unidad"],
                fecha_inicio_plan=act_d["fecha_inicio_plan"],
                fecha_fin_plan=act_d["fecha_fin_plan"],
                fecha_inicio_real=act_d["fecha_inicio_real"],
                fecha_fin_real=act_d["fecha_fin_real"],
                estado=act_d["estado"],
                prioridad=act_d["prioridad"] or 0,
                es_critico=res.es_critico,
                holgura_total=res.holgura_total_horas,
                holgura_libre=res.holgura_libre_horas,
                fecha_inicio_temprano=res.fecha_inicio_temprano,
                fecha_fin_temprano=res.fecha_fin_temprano,
                fecha_inicio_tardio=res.fecha_inicio_tardio,
                fecha_fin_tardia=res.fecha_fin_tardia,
                observaciones=act_d.get("observaciones") or "",
            )
            RepositorioActividadProgramada().actualizar(act)

    return ResultadoCPMOut(
        actividades=[
            {
                "actividad_id": r.actividad_id,
                "es_critico": r.es_critico,
                "holgura_total_horas": r.holgura_total_horas,
                "holgura_libre_horas": r.holgura_libre_horas,
                "fecha_inicio_temprano": r.fecha_inicio_temprano.isoformat() if r.fecha_inicio_temprano else None,
                "fecha_fin_temprano": r.fecha_fin_temprano.isoformat() if r.fecha_fin_temprano else None,
                "fecha_inicio_tardio": r.fecha_inicio_tardio.isoformat() if r.fecha_inicio_tardio else None,
                "fecha_fin_tardia": r.fecha_fin_tardia.isoformat() if r.fecha_fin_tardia else None,
            }
            for r in resultado.actividades
        ],
        actividades_criticas=resultado.actividades_criticas,
        duracion_total_proyecto_horas=resultado.duracion_total_proyecto_horas,
        fecha_fin_proyecto_temprano=resultado.fecha_fin_proyecto_temprano,
        ciclos_detectados=resultado.ciclos_detectados,
        calculado_en=resultado.calculado_en.isoformat(),
    )


# ─── Diagrama de Gantt ─────────────────────────────────────────────────────

class ActividadGanttOut(BaseModel):
    actividad_id: str
    nombre: str
    tipo_actividad: str
    fecha_inicio: date | None = None
    fecha_fin: date | None = None
    duracion_dias: int = 0
    es_critico: bool
    holgura_total_horas: int
    prelaciones: list[str] = []  # IDs de actividades predecesoras
    hitos: list[dict] = []


class GanttOut(BaseModel):
    actividades: list[ActividadGanttOut]
    hitos: list[dict]
    fecha_inicio_proyecto: date | None = None
    fecha_fin_proyecto: date | None = None
    duracion_total_dias: int = 0


@router_programacion.get("/gantt", status_code=200)
def diagrama_gantt(
    usuario: dict = Depends(requerir_usuario),
):
    """
    Devuelve los datos para renderizar un diagrama de Gantt de todas las
    actividades programadas, con fechas temprano/tardío, crítico, holgura,
    prelaciones (para flechas de dependencia) y hitos asociados.
    """
    actividades_d = RepositorioActividadProgramada().listar()
    if not actividades_d:
        return GanttOut(
            actividades=[],
            hitos=[],
            fecha_inicio_proyecto=None,
            fecha_fin_proyecto=None,
            duracion_total_dias=0,
        )

    # Construir entidades de dominio para calcular CPM (si aún no está calculado)
    from ..dominio.entidades.programacion import (
        ActividadProgramada as ActDominio,
        PrecedenciaActividad as PrecDominio,
        UnidadDuracion,
    )

    actividades: list[ActDominio] = []
    act_map: dict[str, dict] = {}
    for a in actividades_d:
        actividades.append(
            ActDominio(
                actividad_id=a["actividad_id"],
                nombre=a["nombre"],
                tipo_actividad=a["tipo_actividad"],
                subdominio_iae_codigo=a["subdominio_iae_codigo"],
                duracion_horas=a["duracion_horas"],
                duracion_unidad=a["duracion_unidad"],
                fecha_inicio_plan=a["fecha_inicio_plan"],
                fecha_fin_plan=a["fecha_fin_plan"],
                fecha_inicio_real=a["fecha_inicio_real"],
                fecha_fin_real=a["fecha_fin_real"],
                estado=a["estado"],
                prioridad=a["prioridad"] or 0,
            )
        )
        act_map[a["actividad_id"]] = a

    # Recopilar prelaciones
    prelaciones: list[PrecDominio] = []
    vistos = set()
    for a in actividades:
        for p_d in RepositorioPrecedenciaActividad().listar_por_actividad(a.actividad_id):
            if p_d["prelacion_id"] not in vistos:
                vistos.add(p_d["prelacion_id"])
                prelaciones.append(
                    PrecDominio(
                        prelacion_id=p_d["prelacion_id"],
                        actividad_origen_id=p_d["actividad_origen_id"],
                        actividad_destino_id=p_d["actividad_destino_id"],
                        tipo_prelacion=p_d["tipo_prelacion"],
                        retardo_horas=p_d["retardo_horas"] or 0,
                        porcentaje_superposicion=p_d["porcentaje_superposicion"] or 0,
                        obligatoria=p_d["obligatoria"] if p_d["obligatoria"] is not None else True,
                    )
                )

    try:
        resultado = calcular_cpm(actividades, prelaciones)
    except ErrorProgramacion:
        resultado = None

    # Índice de prelaciones por destino (para flechas del Gantt)
    prelaciones_por_destino: dict[str, list[str]] = {}
    for p in prelaciones:
        prelaciones_por_destino.setdefault(p.actividad_destino_id, []).append(p.actividad_origen_id)

    # Índice de hitos por actividad
    hitos_por_actividad: dict[str, list[dict]] = {}
    todos_hitos = RepositorioHito().listar()
    for h in todos_hitos:
        if h.get("actividad_id"):
            hitos_por_actividad.setdefault(h["actividad_id"], []).append({
                "hito_id": h["hito_id"],
                "nombre": h["nombre"],
                "tipo": h["tipo"],
                "fecha_planificada": h["fecha_planificada"].isoformat() if h.get("fecha_planificada") else None,
                "fecha_real": h["fecha_real"].isoformat() if h.get("fecha_real") else None,
                "critico": h.get("critico", False),
            })

    # Construir actividades para Gantt
    actividades_gantt: list[ActividadGanttOut] = []
    fecha_inicio_proyecto: date | None = None
    fecha_fin_proyecto: date | None = None
    duracion_total_dias = 0

    for act in actividades:
        act_d = act_map[act.actividad_id]
        # Usar fechas calculadas si están disponibles, si no las planificadas
        fi = act.fecha_inicio_temprano or act.fecha_inicio_plan
        ff = act.fecha_fin_temprano or act.fecha_fin_plan
        dur_dias = act.duracion_dias or 0

        if fi and (fecha_inicio_proyecto is None or fi < fecha_inicio_proyecto):
            fecha_inicio_proyecto = fi
        if ff and (fecha_fin_proyecto is None or ff > fecha_fin_proyecto):
            fecha_fin_proyecto = ff
        duracion_total_dias += dur_dias

        actividades_gantt.append(
            ActividadGanttOut(
                actividad_id=act.actividad_id,
                nombre=act.nombre,
                tipo_actividad=act.tipo_actividad,
                fecha_inicio=fi,
                fecha_fin=ff,
                duracion_dias=dur_dias,
                es_critico=act.es_critico if resultado else bool(act_d.get("es_critico", False)),
                holgura_total_horas=act.holgura_total if resultado else int(act_d.get("holgura_total", 0)),
                prelaciones=prelaciones_por_destino.get(act.actividad_id, []),
                hitos=hitos_por_actividad.get(act.actividad_id, []),
            )
        )

    hitos_out = [
        {
            "hito_id": h["hito_id"],
            "nombre": h["nombre"],
            "actividad_id": h.get("actividad_id"),
            "tipo": h["tipo"],
            "fecha_planificada": h["fecha_planificada"].isoformat() if h.get("fecha_planificada") else None,
            "fecha_real": h["fecha_real"].isoformat() if h.get("fecha_real") else None,
            "critico": h.get("critico", False),
        }
        for h in todos_hitos
    ]

    return GanttOut(
        actividades=[a.model_dump() for a in actividades_gantt],
        hitos=hitos_out,
        fecha_inicio_proyecto=fecha_inicio_proyecto,
        fecha_fin_proyecto=fecha_fin_proyecto,
        duracion_total_dias=duracion_total_dias,
    )


# ─── Sincronización de fechas reales desde mediciones y certificados ──────

class SincronizacionFechasRealesOut(BaseModel):
    actividades_actualizadas: int
    detalles: list[dict]


@router_programacion.post("/sincronizar-fechas-reales", status_code=200)
def sincronizar_fechas_reales(
    usuario: dict = Depends(requerir_roles("admin")),
):
    """
    Sincroniza las fechas reales de inicio y fin de las actividades
    programadas a partir de las mediciones y certificados registrados.

    Para cada actividad programada:
      - fecha_inicio_real = fecha de la primera medición certificada
      - fecha_fin_real = fecha del último certificado emitido

    Solo actualiza actividades que tengan al menos una medición o certificado
    asociado y que aún no tengan fecha real establecida (o que se quiera
    sobrescribir).
    """
    actor_id = usuario.get("usuario_id")
    if not actor_id:
        raise HTTPException(status_code=403, detail="Usuario sin identificador en el token")

    ahora = datetime.now()

    actividades_d = RepositorioActividadProgramada().listar()
    if not actividades_d:
        return SincronizacionFechasRealesOut(
            actividades_actualizadas=0,
            detalles=[],
        )

    detalles: list[dict] = []
    actualizadas = 0

    nucleo = NucleoEpistemicoContable()

    for a in actividades_d:
        aid = a["actividad_id"]

        # Buscar mediciones de esta actividad
        mediciones = RepositorioMedicion().listar_por_actividad(aid)
        # Buscar certificados de esta actividad
        certificados = RepositorioCertificado().listar_por_actividad(aid)

        fecha_inicio_real = a.get("fecha_inicio_real")
        fecha_fin_real = a.get("fecha_fin_real")
        cambios = {}

        # Primera medición certificada como fecha de inicio real
        meds_certificadas = [
            m for m in mediciones
            if m.get("estado") == "CERTIFICADA" and m.get("fecha_medicion")
        ]
        if meds_certificadas:
            primera_med = min(
                meds_certificadas,
                key=lambda m: m["fecha_medicion"],
            )
            fi = primera_med["fecha_medicion"]
            if fecha_inicio_real != fi:
                cambios["fecha_inicio_real"] = {
                    "antes": fecha_inicio_real,
                    "despues": fi.isoformat() if isinstance(fi, date) else str(fi),
                }
                fecha_inicio_real = fi

        # Último certificado como fecha de fin real
        if certificados:
            certs_con_fecha = [
                c for c in certificados
                if c.get("fecha_emision")
            ]
            if certs_con_fecha:
                ultimo_cert = max(
                    certs_con_fecha,
                    key=lambda c: c["fecha_emision"],
                )
                ff = ultimo_cert["fecha_emision"]
                if fecha_fin_real != ff:
                    cambios["fecha_fin_real"] = {
                        "antes": fecha_fin_real,
                        "despues": ff.isoformat() if isinstance(ff, date) else str(ff),
                    }
                    fecha_fin_real = ff

        if cambios:
            # Actualizar la actividad en custodia
            act = ActividadProgramadaCustodia(
                actividad_id=aid,
                nombre=a["nombre"],
                tipo_actividad=a["tipo_actividad"],
                subdominio_iae_codigo=a["subdominio_iae_codigo"],
                duracion_horas=a["duracion_horas"],
                duracion_unidad=a["duracion_unidad"],
                fecha_inicio_plan=a["fecha_inicio_plan"],
                fecha_fin_plan=a["fecha_fin_plan"],
                fecha_inicio_real=fecha_inicio_real,
                fecha_fin_real=fecha_fin_real,
                estado=a["estado"],
                prioridad=a["prioridad"] or 0,
                es_critico=a.get("es_critico", False),
                holgura_total=a.get("holgura_total", 0),
                holgura_libre=a.get("holgura_libre", 0),
                fecha_inicio_temprano=a.get("fecha_inicio_temprano"),
                fecha_fin_temprano=a.get("fecha_fin_temprano"),
                fecha_inicio_tardio=a.get("fecha_inicio_tardio"),
                fecha_fin_tardia=a.get("fecha_fin_tardia"),
                observaciones=a.get("observaciones") or "",
            )
            RepositorioActividadProgramada().actualizar(act)

            # Actualizar en núcleo rizomático
            actualizar_fecha_real_actividad(
                nucleo=nucleo,
                actividad_id=aid,
                fecha_real=fecha_fin_real or fecha_inicio_real or a["fecha_inicio_plan"],
                actor_id=actor_id,
                ahora=ahora,
            )

            actualizadas += 1
            detalles.append({
                "actividad_id": aid,
                "nombre": a["nombre"],
                "cambios": cambios,
            })

    return SincronizacionFechasRealesOut(
        actividades_actualizadas=actualizadas,
        detalles=detalles,
    )


# ─── Endpoint de estado rizomático ─────────────────────────────────────────

class EstadoActividadOut(BaseModel):
    actividad_id: str
    hecho_id: str | None
    tipo: str | None
    estado_economico: str | None
    estado_epistemologico: str | None
    relaciones: dict
    magnitudes: list[dict]


@router_programacion.get("/actividades/{actividad_id}/estado-epistemologico", response_model=EstadoActividadOut)
def obtener_estado_epistemologico(
    actividad_id: str,
    usuario: dict = Depends(requerir_usuario),
):
    """
    Devuelve el estado rizomático de una actividad: hecho económico,
    estado epistemológico, relaciones y magnitudes.
    """
    nucleo = NucleoEpistemicoContable()
    estado = obtener_estado_actividad(nucleo, actividad_id)
    if estado is None:
        raise HTTPException(status_code=404, detail="Actividad no registrada en el núcleo")
    return {
        "actividad_id": actividad_id,
        "hecho_id": estado["hecho_id"],
        "tipo": estado["tipo"],
        "estado_economico": estado["estado_economico"],
        "estado_epistemologico": estado["estado_epistemologico"],
        "relaciones": estado["relaciones"],
        "magnitudes": estado["magnitudes"],
    }
