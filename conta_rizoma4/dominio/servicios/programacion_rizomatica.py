# -*- coding: utf-8 -*-
"""
Servicio de rizomatización de programación por camino crítico (CPM/PERT).
==========================================================================

Registra actividades, precedencias y hitos como hechos económicos en el
núcleo rizomático, estableciendo trazabilidad epistemológica:

  - Actividad planificada/ejecutada: HechoEconomico con magnitud de duración
  - Precedencia: relación entre hechos de actividades (ACTIVIDAD_A PRECEDE ACTIVIDAD_B)
  - Hito: HechoEconomico tipo HITO_ACHICADO con fecha real y desviación
  - Certificado vinculado: el hecho de certificación referencia la actividad

Cada cambio de estado epistemológico (DECLARADO -> CONTRASTADO -> ACEPTADO)
queda trazado en el núcleo.
"""

from __future__ import annotations

from datetime import date, datetime
from decimal import Decimal
from typing import Optional

from ..entidades.contables import Actor, Rol
from ..entidades.economicas import (
    EntidadContable,
    FechaEconomica,
    HechoEconomico,
    EstadoEpistemologico,
    Magnitud,
)
from ..entidades.programacion import (
    ActividadProgramada,
    PrecedenciaActividad,
    Hito,
    EstadoActividad,
    TipoPrelacion,
    TipoHito,
    UnidadDuracion,
)
from ..servicios.nucleo import NucleoEpistemicoContable
from ..excepciones import ErrorDominio


class ErrorProgramacionRizomatica(ErrorDominio):
    """Error específico del módulo de programación rizomática."""


def _actor_existe(nucleo: NucleoEpistemicoContable, actor_id: str) -> None:
    if actor_id not in nucleo.actores:
        raise ErrorProgramacionRizomatica(f"Actor inexistente: {actor_id}")


def registrar_actividad_programada(
    nucleo: NucleoEpistemicoContable,
    actividad: ActividadProgramada,
    actor_id: str,
    ahora: datetime,
) -> str:
    """
    Registra una actividad programada como hecho económico en el núcleo.

    Crea la EntidadContable si no existe y registra un HechoEconomico
    tipo ACTIVIDAD_PLANIFICADA con las magnitudes de duración y fechas.

    Retorna el hecho_id del hecho registrado.
    """
    _actor_existe(nucleo, actor_id)

    # Registrar entidad si no existe
    if actividad.actividad_id not in nucleo.entidades:
        nucleo.registrar_entidad(
            EntidadContable(
                entidad_id=actividad.actividad_id,
                nombre=actividad.nombre,
                moneda="EUR",
            ),
            actor_id=actor_id,
            ahora=ahora,
        )

    # Construir magnitudes económicas
    duracion_centimos = actividad.duracion_horas * 100 if actividad.duracion_horas else 0

    hecho = HechoEconomico(
        hecho_id=f"HE-ACT-{actividad.actividad_id}",
        entidad_id=actividad.actividad_id,
        tipo="ACTIVIDAD_PLANIFICADA",
        descripcion=(
            f"Actividad de programación {actividad.actividad_id}: "
            f"{actividad.nombre} - {actividad.tipo_actividad}"
        ),
        ocurrido=FechaEconomica(
            tipo="EXACTA",
            inicio=actividad.fecha_inicio_plan or date.today(),
        ),
        conocido_en=ahora,
        registrado_en=ahora,
        estado_economico=actividad.estado,
        estado_epistemologico=EstadoEpistemologico.DECLARADO,
        partes=(),
        magnitudes=(
            Magnitud(tipo="duracion_horas", importe=actividad.duracion_horas or 0, moneda="HRS"),
            Magnitud(tipo="prioridad", importe=actividad.prioridad or 0, moneda="EUR"),
        ),
        relaciones={
            "subdominio_iae": actividad.subdominio_iae_codigo,
            "tipo_actividad": actividad.tipo_actividad,
            "unidad_duracion": actividad.duracion_unidad,
        },
    )

    nucleo.registrar_hecho(hecho, actor_id)
    return hecho.hecho_id


def registrar_precedencia(
    nucleo: NucleoEpistemicoContable,
    precedencia: PrecedenciaActividad,
    actor_id: str,
    ahora: datetime,
) -> str:
    """
    Registra una precedencia entre dos actividades como relación de hechos.

    Requiere que ambas actividades ya estén registradas como hechos en el núcleo.
    Crea una relación de tipo 'PRECEDE' entre el hecho de la actividad origen
    y el hecho de la actividad destino.

    Retorna el hecho_id del hecho de origen (modificado).
    """
    _actor_existe(nucleo, actor_id)

    origen_id = f"HE-ACT-{precedencia.actividad_origen_id}"
    destino_id = f"HE-ACT-{precedencia.actividad_destino_id}"

    if origen_id not in nucleo.hechos:
        raise ErrorProgramacionRizomatica(
            f"Actividad origen no registrada como hecho: {precedencia.actividad_origen_id}"
        )
    if destino_id not in nucleo.hechos:
        raise ErrorProgramacionRizomatica(
            f"Actividad destino no registrada como hecho: {precedencia.actividad_destino_id}"
        )

    anterior = dict(nucleo.hechos[origen_id].relaciones)
    nucleo.hechos[origen_id].relaciones[
        f"PRECEDE:{destino_id}"
    ] = destino_id
    posterior = dict(nucleo.hechos[origen_id].relaciones)

    nucleo._registrar_evento(
        "HECHO_RELACIONADO",
        origen_id,
        actor_id,
        ahora,
        anterior,
        posterior,
        "Precedencia entre actividades",
        (destino_id,),
        {
            "relacion": "PRECEDE",
            "tipo_prelacion": precedencia.tipo_prelacion,
            "retardo_horas": precedencia.retardo_horas,
            "porcentaje_superposicion": precedencia.porcentaje_superposicion,
            "obligatoria": precedencia.obligatoria,
        },
    )
    return origen_id


def registrar_hito(
    nucleo: NucleoEpistemicoContable,
    hito: Hito,
    actor_id: str,
    ahora: datetime,
) -> str:
    """
    Registra un hito como hecho económico en el núcleo.

    Si el hito está vinculado a una actividad, relaciona el hecho del hito
    con el hecho de la actividad mediante la relación 'HITO_DE'.

    Retorna el hecho_id del hecho del hito.
    """
    _actor_existe(nucleo, actor_id)

    hecho_id = f"HE-HIT-{hito.hito_id}"

    hecho = HechoEconomico(
        hecho_id=hecho_id,
        entidad_id=hito.actividad_id or hito.hito_id,
        tipo="HITO_ACHICADO",
        descripcion=(
            f"Hito de programación {hito.hito_id}: {hito.nombre} "
            f"({hito.tipo})"
        ),
        ocurrido=FechaEconomica(
            tipo="EXACTA",
            inicio=hito.fecha_planificada or date.today(),
        ),
        conocido_en=ahora,
        registrado_en=ahora,
        estado_economico="CONFIRMADO" if hito.fecha_real else "PENDIENTE",
        estado_epistemologico=EstadoEpistemologico.DECLARADO,
        partes=(),
        magnitudes=(),
        relaciones={
            "tipo_hito": hito.tipo,
            "critico": str(hito.critico),
        },
    )

    nucleo.registrar_hecho(hecho, actor_id)

    # Relacionar con la actividad si existe
    if hito.actividad_id and hito.actividad_id in nucleo.entidades:
        hecho_actividad_id = f"HE-ACT-{hito.actividad_id}"
        if hecho_actividad_id in nucleo.hechos:
            anterior = dict(nucleo.hechos[hecho_actividad_id].relaciones)
            nucleo.hechos[hecho_actividad_id].relaciones[
                f"HITO_DE:{hecho_id}"
            ] = hecho_id
            posterior = dict(nucleo.hechos[hecho_actividad_id].relaciones)
            nucleo._registrar_evento(
                "HECHO_RELACIONADO",
                hecho_actividad_id,
                actor_id,
                ahora,
                anterior,
                posterior,
                "Hito vinculado a actividad",
                (hecho_id,),
                {"relacion": "HITO_DE", "tipo_hito": hito.tipo},
            )

    return hecho_id


def actualizar_fecha_real_actividad(
    nucleo: NucleoEpistemicoContable,
    actividad_id: str,
    fecha_real: date,
    actor_id: str,
    ahora: datetime,
) -> None:
    """
    Actualiza la fecha real de una actividad y cambia su estado epistemológico
    a CONTRASTADO cuando tiene fecha real registrada.
    """
    _actor_existe(nucleo, actor_id)

    hecho_id = f"HE-ACT-{actividad_id}"
    if hecho_id not in nucleo.hechos:
        raise ErrorProgramacionRizomatica(
            f"Actividad no registrada como hecho: {actividad_id}"
        )

    hecho = nucleo.hechos[hecho_id]
    anterior_estado = hecho.estado_epistemologico
    hecho.estado_epistemologico = EstadoEpistemologico.CONTRASTADO_PARCIALMENTE
    hecho.relaciones["fecha_real"] = fecha_real.isoformat()

    nucleo._registrar_evento(
        "ESTADO_EPISTEMICO_CAMBIADO",
        hecho_id,
        actor_id,
        ahora,
        anterior_estado.value,
        hecho.estado_epistemologico.value,
        "Fecha real de actividad registrada",
        (),
        {"fecha_real": fecha_real.isoformat()},
    )


def vincular_certificado_con_actividad(
    nucleo: NucleoEpistemicoContable,
    certificado_id: str,
    actividad_id: str,
    actor_id: str,
    ahora: datetime,
) -> None:
    """
    Vincula un certificado (hecho de contabilidad) con una actividad de
    programación, estableciendo trazabilidad entre la operación contable
    y la actividad programada.
    """
    _actor_existe(nucleo, actor_id)

    hecho_certificado_id = f"HE-CERT-{certificado_id}"
    hecho_actividad_id = f"HE-ACT-{actividad_id}"

    if hecho_certificado_id not in nucleo.hechos:
        raise ErrorProgramacionRizomatica(
            f"Certificado no registrado como hecho: {certificado_id}"
        )
    if hecho_actividad_id not in nucleo.hechos:
        raise ErrorProgramacionRizomatica(
            f"Actividad no registrada como hecho: {actividad_id}"
        )

    anterior = dict(nucleo.hechos[hecho_certificado_id].relaciones)
    nucleo.hechos[hecho_certificado_id].relaciones[
        f"RELACIONA_CON:{hecho_actividad_id}"
    ] = hecho_actividad_id
    posterior = dict(nucleo.hechos[hecho_certificado_id].relaciones)

    nucleo._registrar_evento(
        "HECHO_RELACIONADO",
        hecho_certificado_id,
        actor_id,
        ahora,
        anterior,
        posterior,
        "Certificado vinculado a actividad de programación",
        (hecho_actividad_id,),
        {"relacion": "RELACIONA_CON", "tipo_objeto_destino": "ACTIVIDAD"},
    )


def cambiar_estado_epistemologico_actividad(
    nucleo: NucleoEpistemicoContable,
    actividad_id: str,
    nuevo_estado: EstadoEpistemologico,
    actor_id: str,
    ahora: datetime,
    motivo: str,
    evidencia_ids: tuple[str, ...] = (),
) -> None:
    """
    Cambia el estado epistemológico de una actividad (ej. DECLARADO ->
    CONTRASTADO_PARCIALMENTE -> ACEPTADO).
    """
    _actor_existe(nucleo, actor_id)

    hecho_id = f"HE-ACT-{actividad_id}"
    if hecho_id not in nucleo.hechos:
        raise ErrorProgramacionRizomatica(
            f"Actividad no registrada como hecho: {actividad_id}"
        )

    nucleo.cambiar_estado_epistemologico(
        hecho_id=hecho_id,
        nuevo=nuevo_estado,
        actor_id=actor_id,
        ahora=ahora,
        motivo=motivo,
        evidencia_ids=evidencia_ids,
    )


def obtener_estado_actividad(
    nucleo: NucleoEpistemicoContable,
    actividad_id: str,
) -> Optional[dict]:
    """
    Retorna el estado epistemológico y relaciones de una actividad registrada.
    """
    hecho_id = f"HE-ACT-{actividad_id}"
    if hecho_id not in nucleo.hechos:
        return None

    hecho = nucleo.hechos[hecho_id]
    return {
        "hecho_id": hecho.hecho_id,
        "tipo": hecho.tipo,
        "estado_economico": hecho.estado_economico,
        "estado_epistemologico": hecho.estado_epistemologico.value,
        "relaciones": dict(hecho.relaciones),
        "magnitudes": [
            {"tipo": m.tipo, "importe": m.importe, "moneda": m.moneda}
            for m in hecho.magnitudes
        ],
    }
