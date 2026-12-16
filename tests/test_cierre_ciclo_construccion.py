# -*- coding: utf-8 -*-
"""
Tests de cierre de ciclo rizomático para Construcción (IAE División 5).

Verifica el flujo cerrado:
    Obra → Medición → Certificado → Asiento PGC

con trazabilidad completa en el núcleo rizomático (HechoEconomico con
relaciones sectoriales: actividad_id, certificado_id, arquetipo_aplicado, etc.).
"""
from __future__ import annotations

from datetime import date, datetime
from decimal import Decimal

import pytest

from conta_rizoma4.dominio.casos_uso.obra import (
    certificar_medicion,
    registrar_alta_obra,
    registrar_medicion,
)
from conta_rizoma4.dominio.entidades.construccion import (
    EstadoCertificado,
    EstadoMedicion,
    EstadoObra,
    Medicion,
    Obra,
    PartidaPresupuesto,
)
from conta_rizoma4.dominio.entidades.contables import Actor, Rol
from conta_rizoma4.dominio.entidades.economicas import EntidadContable
from conta_rizoma4.dominio.iae.arquetipos_construccion import (
    ARQUETIPOS_CONSTRUCCION,
    obtener_arquetipo_construccion,
    listar_arquetipos_construccion,
)
from conta_rizoma4.dominio.iae.estructura_iae import obtener_subdominio
from conta_rizoma4.dominio.servicios.nucleo import NucleoEpistemicoContable


# =============================================================================
# Flujo cerrado: obra → medición → certificado → asiento PGC
# =============================================================================


def _crear_nucleo_con_obra():
    """Crea un núcleo con una obra y una medición ya registradas."""
    nucleo = NucleoEpistemicoContable()
    actor_id = "TECNICO-01"

    nucleo.registrar_actor(
        Actor(actor_id=actor_id, nombre=actor_id, tipo="HUMANO", rol=Rol.OPERARIO),
        ahora=datetime.now(),
    )
    nucleo.registrar_entidad(
        EntidadContable(
            entidad_id="OBRA-001",
            nombre="Obra de edificación Madrid",
            moneda="EUR",
        ),
        actor_id=actor_id,
        ahora=datetime.now(),
    )

    obra = Obra(
        obra_id="OBRA-001",
        nombre="Obra de edificación Madrid",
        codigo_obra="OB-2024-001",
        expediente="EXP-2024-001",
        cliente_id="CLIENTE-001",
        subdominio_iae_codigo="5",
        fecha_inicio=date(2024, 1, 15),
        fecha_fin_prevista=date(2025, 6, 30),
        presupuesto_total=Decimal("500000.00"),
        estado=EstadoObra.EN_EJECUCION,
    )
    registrar_alta_obra(nucleo=nucleo, obra=obra, actor_id=actor_id)

    partida = PartidaPresupuesto(
        partida_id="PART-001",
        actividad_id="OBRA-001",
        codigo_capitulo="1.1.1",
        descripcion="Hormigón estructural",
        unidad_medida="m3",
        cantidad_presupuestada=Decimal("1000.00"),
        precio_unitario_presupuesto=Decimal("120.00"),
        cantidad_ejecutada=Decimal("250.00"),
        estado="EJECUCION",
    )

    medicion = Medicion(
        medicion_id="MED-001",
        actividad_id="OBRA-001",
        partida_id="PART-001",
        cantidad_medida=Decimal("250.00"),
        fecha_medicion=date(2024, 6, 30),
        estado=EstadoMedicion.CERTIFICADA,
        observaciones="Primera certificación de avance",
    )
    registrar_medicion(nucleo=nucleo, medicion=medicion, actor_id=actor_id)

    return nucleo, obra, partida, medicion, actor_id


def test_flujo_cerrado_obra_medicion_certificado_asiento():
    """Flujo cerrado: obra → medición → certificado → asiento PGC cuadrado."""
    nucleo, obra, partida, medicion, actor_id = _crear_nucleo_con_obra()

    # Certificar la medición: genera el certificado y el asiento contable
    resultado = certificar_medicion(
        nucleo=nucleo,
        medicion=medicion,
        partida=partida,
        actor_id=actor_id,
        numero_certificado="CERT-2024-001",
        fecha_emision=date(2024, 7, 15),
        tipo_iva=Decimal("21"),
    )

    # El certificado se generó con el importe correcto
    # 250 m3 × 120 EUR/m3 = 30000 EUR base
    assert resultado.certificado.importe_base == Decimal("30000.00")
    assert resultado.certificado.importe_iva == Decimal("6300.00")
    assert resultado.certificado.importe_total == Decimal("36300.00")

    # El asiento cuadra: debe = haber
    assert resultado.asiento_propuesto.cuadra
    assert (
        resultado.asiento_propuesto.importe_total_debe
        == resultado.asiento_propuesto.importe_total_haber
        == 36300  # 30000 base + 6300 IVA
    )

    # Las líneas del asiento: 430 debe (total), 700 haber (base), 4721 haber (IVA)
    lineas = resultado.asiento_propuesto.lineas
    cuentas_debe = [l for l in lineas if l.debe > 0]
    cuentas_haber = [l for l in lineas if l.haber > 0]
    assert any(l.cuenta == "430" for l in cuentas_debe)
    assert any(l.cuenta == "700" for l in cuentas_haber)
    assert any(l.cuenta == "4721" for l in cuentas_haber)

    # El hecho económico está registrado en el núcleo con trazabilidad
    assert resultado.hecho_id.startswith("HE-CERT-")


def test_flujo_cerrado_arquetipo_certificacion():
    """Certificación genera asiento cuadrado con ARC-CON-CERTIFICACION."""
    nucleo, obra, partida, medicion, actor_id = _crear_nucleo_con_obra()

    resultado = certificar_medicion(
        nucleo=nucleo,
        medicion=medicion,
        partida=partida,
        actor_id=actor_id,
        numero_certificado="CERT-2024-002",
        fecha_emision=date(2024, 7, 15),
        tipo_iva=Decimal("21"),
    )

    assert resultado.asiento_propuesto.cuadra
    assert (
        resultado.asiento_propuesto.importe_total_debe
        == resultado.asiento_propuesto.importe_total_haber
        == 36300
    )

    lineas = resultado.asiento_propuesto.lineas
    cuentas_debe = [l for l in lineas if l.debe > 0]
    cuentas_haber = [l for l in lineas if l.haber > 0]
    assert any(l.cuenta == "430" for l in cuentas_debe)
    assert any(l.cuenta == "700" for l in cuentas_haber)
    assert any(l.cuenta == "4721" for l in cuentas_haber)


def test_arquetipos_construccion_registrados():
    """Los arquetipos de construcción están registrados y cuadrados."""
    arquetipos = listar_arquetipos_construccion()
    assert len(arquetipos) > 0

    ids_esperados = {
        "ARC-CON-CERTIFICACION",
        "ARC-CON-OBRA-EJECUTADA-PENDIENTE",
        "ARC-CON-SUBCONTRATA",
        "ARC-CON-MATERIALES",
        "ARC-CON-MAQUINARIA",
        "ARC-CON-NOMINA-OBRA",
        "ARC-CON-ENERGIA-OBRA",
        "ARC-CON-TRASLADO-INTERNO",
    }
    ids_registrados = {a.arquetipo_id for a in arquetipos}
    assert ids_esperados.issubset(ids_registrados)

    for arq in arquetipos:
        assert arq.cuentas_debe, f"{arq.arquetipo_id} sin cuentas de debe"
        assert arq.cuentas_haber, f"{arq.arquetipo_id} sin cuentas de haber"
        assert arq.subdominio_codigo == "5"


def test_obtener_arquetipo_construccion():
    """Se puede obtener cada arquetipo de construcción por su ID."""
    arq = obtener_arquetipo_construccion("ARC-CON-CERTIFICACION")
    assert arq is not None
    assert arq.arquetipo_id == "ARC-CON-CERTIFICACION"
    assert arq.subdominio_codigo == "5"
    assert arq.codigo_iae_grupo == "510"

    arq_436 = obtener_arquetipo_construccion("ARC-CON-OBRA-EJECUTADA-PENDIENTE")
    assert arq_436 is not None
    assert arq_436.arquetipo_id == "ARC-CON-OBRA-EJECUTADA-PENDIENTE"


def test_subdominio_iae_construccion_registrado():
    """El subdominio IAE 5 (Construcción) está registrado en estructura_iae."""
    sub = obtener_subdominio("5")
    assert sub is not None
    assert sub.nombre == "Construcción"
    assert sub.dominio_codigo == "1"  # División 5, Sección 1 (dominio económico)


def test_flujo_cerrado_registra_hecho_con_trazabilidad_completa():
    """El hecho económico registrado tiene trazabilidad completa de construcción."""
    nucleo, obra, partida, medicion, actor_id = _crear_nucleo_con_obra()

    resultado = certificar_medicion(
        nucleo=nucleo,
        medicion=medicion,
        partida=partida,
        actor_id=actor_id,
        numero_certificado="CERT-2024-003",
        fecha_emision=date(2024, 7, 15),
        tipo_iva=Decimal("21"),
    )

    hecho = next(
        h for h in nucleo.hechos.values() if h.hecho_id == resultado.hecho_id
    )
    # Trazabilidad sectorial
    assert hecho.relaciones["certificado_id"] == "CERT-MED-001"
    assert hecho.relaciones["numero_certificado"] == "CERT-2024-003"
    assert hecho.relaciones["codigo_iae_division"] == "5"
    assert hecho.relaciones["arquetipo_aplicado"] == "ARC-CON-CERTIFICACION"

    # Magnitudes económicas del hecho (importe en EUR como entero, según _centimos)
    magnitudes_por_tipo = {m.tipo: m.importe for m in hecho.magnitudes}
    assert magnitudes_por_tipo["importe_base"] == 30000  # 30000 EUR
    assert magnitudes_por_tipo["importe_iva"] == 6300  # 6300 EUR
    assert magnitudes_por_tipo["importe_total"] == 36300  # 36300 EUR
