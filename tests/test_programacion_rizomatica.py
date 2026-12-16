# -*- coding: utf-8 -*-
"""
Tests de rizomatización de programación (CPM/PERT).
====================================================

Verifica que las actividades, precedencias y hitos se registren como
hechos económicos en el núcleo rizomático con trazabilidad completa.
"""
from __future__ import annotations

from datetime import date, datetime
from decimal import Decimal

import pytest

from conta_rizoma4.dominio.entidades.contables import Actor, Rol
from conta_rizoma4.dominio.entidades.economicas import EntidadContable, EstadoEpistemologico
from conta_rizoma4.dominio.entidades.programacion import (
    ActividadProgramada,
    PrecedenciaActividad,
    Hito,
    UnidadDuracion,
    TipoPrelacion,
)
from conta_rizoma4.dominio.servicios.nucleo import NucleoEpistemicoContable
from conta_rizoma4.dominio.servicios.programacion_rizomatica import (
    registrar_actividad_programada,
    registrar_precedencia,
    registrar_hito,
    actualizar_fecha_real_actividad,
    vincular_certificado_con_actividad,
    cambiar_estado_epistemologico_actividad,
    obtener_estado_actividad,
    ErrorProgramacionRizomatica,
)


# =============================================================================
# Fixtures
# =============================================================================

def _crear_nucleo_con_actor():
    """Crea un núcleo con un actor registrado."""
    nucleo = NucleoEpistemicoContable()
    ahora = datetime.now()
    nucleo.registrar_actor(
        Actor(actor_id="USER-01", nombre="Usuario Test", tipo="HUMANO", rol=Rol.OPERARIO),
        ahora=ahora,
    )
    return nucleo, ahora


# =============================================================================
# Tests de registro de actividad programada
# =============================================================================


def test_registrar_actividad_programada_en_nucleo():
    """Registrar una actividad debe crear un hecho en el núcleo."""
    nucleo, ahora = _crear_nucleo_con_actor()

    actividad = ActividadProgramada(
        actividad_id="ACT-001",
        nombre="Montaje de estructura",
        tipo_actividad="obra",
        subdominio_iae_codigo="5",
        duracion_horas=40,
        duracion_unidad=UnidadDuracion.DIAS,
        fecha_inicio_plan=date(2025, 2, 3),
        fecha_fin_plan=date(2025, 2, 7),
        estado="PLANIFICADA",
        prioridad=1,
    )

    hecho_id = registrar_actividad_programada(
        nucleo=nucleo,
        actividad=actividad,
        actor_id="USER-01",
        ahora=ahora,
    )

    assert hecho_id == "HE-ACT-ACT-001"

    # Verificar que el hecho está en el núcleo
    assert hecho_id in nucleo.hechos
    hecho = nucleo.hechos[hecho_id]
    assert hecho.tipo == "ACTIVIDAD_PLANIFICADA"
    assert hecho.entidad_id == "ACT-001"
    assert hecho.estado_epistemologico == EstadoEpistemologico.DECLARADO

    # Verificar magnitudes
    magnitudes_por_tipo = {m.tipo: m.importe for m in hecho.magnitudes}
    assert magnitudes_por_tipo["duracion_horas"] == 40
    assert magnitudes_por_tipo["prioridad"] == 1

    # Verificar relaciones
    assert hecho.relaciones["subdominio_iae"] == "5"
    assert hecho.relaciones["tipo_actividad"] == "obra"
    assert hecho.relaciones["unidad_duracion"] == "DIAS"


def test_entidad_registrada_en_nucleo():
    """La entidad de la actividad debe existir en el núcleo."""
    nucleo, ahora = _crear_nucleo_con_actor()

    actividad = ActividadProgramada(
        actividad_id="ACT-002",
        nombre="Cerramientos",
        tipo_actividad="obra",
        subdominio_iae_codigo="5",
        duracion_horas=60,
        duracion_unidad=UnidadDuracion.DIAS,
    )

    registrar_actividad_programada(
        nucleo=nucleo,
        actividad=actividad,
        actor_id="USER-01",
        ahora=ahora,
    )

    assert "ACT-002" in nucleo.entidades
    entidad = nucleo.entidades["ACT-002"]
    assert entidad.nombre == "Cerramientos"
    assert entidad.moneda == "EUR"


# =============================================================================
# Tests de registro de precedencia
# =============================================================================


def test_registrar_precedencia_entre_actividades():
    """Registrar una precedencia debe crear una relación entre hechos."""
    nucleo, ahora = _crear_nucleo_con_actor()

    # Primero registrar ambas actividades
    act_a = ActividadProgramada(
        actividad_id="ACT-A",
        nombre="Actividad A",
        tipo_actividad="servicio",
        subdominio_iae_codigo="0",
        duracion_horas=10,
        duracion_unidad=UnidadDuracion.DIAS,
    )
    act_b = ActividadProgramada(
        actividad_id="ACT-B",
        nombre="Actividad B",
        tipo_actividad="servicio",
        subdominio_iae_codigo="0",
        duracion_horas=5,
        duracion_unidad=UnidadDuracion.DIAS,
    )

    registrar_actividad_programada(nucleo=nucleo, actividad=act_a, actor_id="USER-01", ahora=ahora)
    registrar_actividad_programada(nucleo=nucleo, actividad=act_b, actor_id="USER-01", ahora=ahora)

    # Registrar precedencia A -> B
    precedencia = PrecedenciaActividad(
        prelacion_id="PREL-001",
        actividad_origen_id="ACT-A",
        actividad_destino_id="ACT-B",
        tipo_prelacion="FS",
        retardo_horas=0,
        porcentaje_superposicion=0,
        obligatoria=True,
    )

    hecho_origen_id = registrar_precedencia(
        nucleo=nucleo,
        precedencia=precedencia,
        actor_id="USER-01",
        ahora=ahora,
    )

    assert hecho_origen_id == "HE-ACT-ACT-A"

    # Verificar relación en el hecho de origen
    hecho_a = nucleo.hechos[hecho_origen_id]
    assert "PRECEDE:HE-ACT-ACT-B" in hecho_a.relaciones
    assert hecho_a.relaciones["PRECEDE:HE-ACT-ACT-B"] == "HE-ACT-ACT-B"


def test_precedencia_requiere_actividades_registradas():
    """No se puede registrar precedencia si las actividades no existen en el núcleo."""
    nucleo, ahora = _crear_nucleo_con_actor()

    precedencia = PrecedenciaActividad(
        prelacion_id="PREL-001",
        actividad_origen_id="ACT-INEXISTENTE",
        actividad_destino_id="ACT-B",
        tipo_prelacion="FS",
        retardo_horas=0,
        porcentaje_superposicion=0,
        obligatoria=True,
    )

    with pytest.raises(ErrorProgramacionRizomatica):
        registrar_precedencia(
            nucleo=nucleo,
            precedencia=precedencia,
            actor_id="USER-01",
            ahora=ahora,
        )


# =============================================================================
# Tests de registro de hito
# =============================================================================


def test_registrar_hito_vinculado_a_actividad():
    """Registrar un hito debe crear un hecho y relacionarlo con la actividad."""
    nucleo, ahora = _crear_nucleo_con_actor()

    # Registrar actividad primero
    actividad = ActividadProgramada(
        actividad_id="ACT-001",
        nombre="Montaje",
        tipo_actividad="obra",
        subdominio_iae_codigo="5",
        duracion_horas=40,
        duracion_unidad=UnidadDuracion.DIAS,
    )
    registrar_actividad_programada(
        nucleo=nucleo,
        actividad=actividad,
        actor_id="USER-01",
        ahora=ahora,
    )

    # Registrar hito vinculado
    hito = Hito(
        hito_id="HIT-001",
        nombre="Estructura lista",
        actividad_id="ACT-001",
        tipo="ENTREGA",
        fecha_planificada=date(2025, 2, 7),
        fecha_real=None,
        critico=True,
    )

    hecho_id = registrar_hito(
        nucleo=nucleo,
        hito=hito,
        actor_id="USER-01",
        ahora=ahora,
    )

    assert hecho_id == "HE-HIT-HIT-001"
    assert hecho_id in nucleo.hechos

    hecho_hito = nucleo.hechos[hecho_id]
    assert hecho_hito.tipo == "HITO_ACHICADO"
    assert hecho_hito.estado_economico == "PENDIENTE"

    # Verificar relación con la actividad
    hecho_actividad = nucleo.hechos["HE-ACT-ACT-001"]
    assert "HITO_DE:HE-HIT-HIT-001" in hecho_actividad.relaciones


# =============================================================================
# Tests de actualización de fecha real
# =============================================================================


def test_actualizar_fecha_real_actividad():
    """Actualizar la fecha real debe cambiar el estado epistemológico."""
    nucleo, ahora = _crear_nucleo_con_actor()

    actividad = ActividadProgramada(
        actividad_id="ACT-001",
        nombre="Montaje",
        tipo_actividad="obra",
        subdominio_iae_codigo="5",
        duracion_horas=40,
        duracion_unidad=UnidadDuracion.DIAS,
    )
    registrar_actividad_programada(
        nucleo=nucleo,
        actividad=actividad,
        actor_id="USER-01",
        ahora=ahora,
    )

    # Verificar estado inicial
    estado_inicial = obtener_estado_actividad(nucleo, "ACT-001")
    assert estado_inicial["estado_epistemologico"] == "DECLARADO"

    # Actualizar fecha real
    actualizar_fecha_real_actividad(
        nucleo=nucleo,
        actividad_id="ACT-001",
        fecha_real=date(2025, 2, 10),
        actor_id="USER-01",
        ahora=ahora,
    )

    # Verificar nuevo estado
    estado_final = obtener_estado_actividad(nucleo, "ACT-001")
    assert estado_final["estado_epistemologico"] == "CONTRASTADO_PARCIALMENTE"
    assert estado_final["relaciones"]["fecha_real"] == "2025-02-10"


# =============================================================================
# Tests de cambio de estado epistemológico
# =============================================================================


def test_cambiar_estado_epistemologico_actividad():
    """Cambiar el estado epistemológico debe ser trazable."""
    nucleo, ahora = _crear_nucleo_con_actor()

    actividad = ActividadProgramada(
        actividad_id="ACT-001",
        nombre="Montaje",
        tipo_actividad="obra",
        subdominio_iae_codigo="5",
        duracion_horas=40,
        duracion_unidad=UnidadDuracion.DIAS,
    )
    registrar_actividad_programada(
        nucleo=nucleo,
        actividad=actividad,
        actor_id="USER-01",
        ahora=ahora,
    )

    # Cambiar a ACEPTADO (requiere pasar por CONTRASTADO_PARCIALMENTE primero)
    cambiar_estado_epistemologico_actividad(
        nucleo=nucleo,
        actividad_id="ACT-001",
        nuevo_estado=EstadoEpistemologico.CONTRASTADO_PARCIALMENTE,
        actor_id="USER-01",
        ahora=ahora,
        motivo="Revisión de ingeniería completada",
    )

    estado = obtener_estado_actividad(nucleo, "ACT-001")
    assert estado["estado_epistemologico"] == "CONTRASTADO_PARCIALMENTE"


def test_obtener_estado_actividad_no_existente():
    """Obtener estado de actividad no registrada debe retornar None."""
    nucleo, ahora = _crear_nucleo_con_actor()

    estado = obtener_estado_actividad(nucleo, "ACT-INEXISTENTE")
    assert estado is None


# =============================================================================
# Tests de vinculación de certificado con actividad
# =============================================================================


def test_vincular_certificado_con_actividad():
    """Vincular un certificado con una actividad debe crear relación entre hechos."""
    nucleo, ahora = _crear_nucleo_con_actor()

    # Registrar actividad
    actividad = ActividadProgramada(
        actividad_id="ACT-001",
        nombre="Montaje",
        tipo_actividad="obra",
        subdominio_iae_codigo="5",
        duracion_horas=40,
        duracion_unidad=UnidadDuracion.DIAS,
    )
    registrar_actividad_programada(
        nucleo=nucleo,
        actividad=actividad,
        actor_id="USER-01",
        ahora=ahora,
    )

    # Registrar hecho de certificado (simulado desde contabilidad)
    from conta_rizoma4.dominio.entidades.contables import Actor as ActorContable
    from conta_rizoma4.dominio.entidades.economicas import (
        FechaEconomica,
        HechoEconomico,
        Magnitud,
    )

    hecho_certificado = HechoEconomico(
        hecho_id="HE-CERT-CERT-001",
        entidad_id="ACT-001",
        tipo="CERTIFICACION",
        descripcion="Certificado de avance de obra",
        ocurrido=FechaEconomica(tipo="EXACTA", inicio=date(2025, 2, 15)),
        conocido_en=ahora,
        registrado_en=ahora,
        estado_economico="CONTABILIZADA",
        estado_epistemologico=EstadoEpistemologico.DECLARADO,
        partes=(),
        magnitudes=(
            Magnitud(tipo="importe_base", importe=3000000, moneda="EUR"),
            Magnitud(tipo="importe_iva", importe=630000, moneda="EUR"),
        ),
        relaciones={},
    )
    nucleo.registrar_hecho(hecho_certificado, actor_id="USER-01")

    # Vincular certificado con actividad
    vincular_certificado_con_actividad(
        nucleo=nucleo,
        certificado_id="CERT-001",
        actividad_id="ACT-001",
        actor_id="USER-01",
        ahora=ahora,
    )

    # Verificar relación en el hecho del certificado
    hecho_cert = nucleo.hechos["HE-CERT-CERT-001"]
    assert "RELACIONA_CON:HE-ACT-ACT-001" in hecho_cert.relaciones
    assert hecho_cert.relaciones["RELACIONA_CON:HE-ACT-ACT-001"] == "HE-ACT-ACT-001"
