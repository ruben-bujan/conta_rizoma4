# -*- coding: utf-8 -*-
"""
Tests de contabilidad automática para dominios no económicos.
Verifica arquetipos, casos de uso y flujo end-to-end documento → asiento.
"""

from __future__ import annotations

from datetime import date, datetime
from decimal import Decimal

import pytest

from conta_rizoma4.dominio.casos_uso.obra import (
    _aplicar_arquetipo_a_lineas,
)
from conta_rizoma4.dominio.casos_uso.ciencia import (
    emitir_operacion_ciencia_contabilizada,
)
from conta_rizoma4.dominio.casos_uso.clinico import (
    emitir_operacion_clinica_contabilizada,
)
from conta_rizoma4.dominio.casos_uso.fiabilidad import (
    emitir_operacion_fiabilidad_contabilizada,
)
from conta_rizoma4.dominio.casos_uso.informatica import (
    emitir_operacion_informatica_contabilizada,
)
from conta_rizoma4.dominio.casos_uso.juridico import (
    emitir_operacion_juridica_contabilizada,
)
from conta_rizoma4.dominio.iae.arquetipos_ciencia import (
    obtener_arquetipo_ciencia,
    listar_arquetipos_ciencia,
)
from conta_rizoma4.dominio.iae.arquetipos_clinico import (
    obtener_arquetipo_clinico,
    listar_arquetipos_clinico,
)
from conta_rizoma4.dominio.iae.arquetipos_fiabilidad import (
    obtener_arquetipo_fiabilidad,
    listar_arquetipos_fiabilidad,
)
from conta_rizoma4.dominio.iae.arquetipos_informatica import (
    obtener_arquetipo_informatica,
    listar_arquetipos_informatica,
)
from conta_rizoma4.dominio.iae.arquetipos_juridico import (
    obtener_arquetipo_juridico,
    listar_arquetipos_juridico,
)
from conta_rizoma4.dominio.iae.estructura_iae import (
    obtener_subdominio,
    listar_subdominios_por_dominio,
)
from conta_rizoma4.dominio.servicios.nucleo import (
    NucleoEpistemicoContable,
)


# =============================================================================
# Arquetipos: cuadratura y cuentas PGC existentes
# =============================================================================

@pytest.mark.parametrize("mod_name,listar_fn", [
    ("ciencia", listar_arquetipos_ciencia),
    ("clinico", listar_arquetipos_clinico),
    ("fiabilidad", listar_arquetipos_fiabilidad),
    ("informatica", listar_arquetipos_informatica),
    ("juridico", listar_arquetipos_juridico),
])
def test_arquetipos_cuadran(mod_name, listar_fn):
    """Cada arquetipo de los 5 dominios debe tener debe y haber (doble entrada)."""
    arquetipos = listar_fn()
    assert len(arquetipos) > 0, f"No hay arquetipos para {mod_name}"
    for arq in arquetipos:
        assert arq.cuentas_debe, f"{arq.arquetipo_id} sin cuentas de debe"
        assert arq.cuentas_haber, f"{arq.arquetipo_id} sin cuentas de haber"
        # Todas las cuentas deben ser PGC existentes (4 dígitos numéricos)
        for c in arq.cuentas_debe + arq.cuentas_haber:
            assert c.isdigit() and len(c) in (3, 4), f"Cuenta PGC inválida: {c}"


@pytest.mark.parametrize("mod_name,arquetipo_id,obtener_fn,listar_fn", [
    ("ciencia", "ARC-CIE-SERVICIO", obtener_arquetipo_ciencia, listar_arquetipos_ciencia),
    ("ciencia", "ARC-CIE-GASTO", obtener_arquetipo_ciencia, listar_arquetipos_ciencia),
    ("ciencia", "ARC-CIE-SUBVENCION", obtener_arquetipo_ciencia, listar_arquetipos_ciencia),
    ("clinico", "ARC-CLI-SERVICIO", obtener_arquetipo_clinico, listar_arquetipos_clinico),
    ("clinico", "ARC-CLI-GASTO", obtener_arquetipo_clinico, listar_arquetipos_clinico),
    ("fiabilidad", "ARC-FIA-SERVICIO", obtener_arquetipo_fiabilidad, listar_arquetipos_fiabilidad),
    ("fiabilidad", "ARC-FIA-GASTO", obtener_arquetipo_fiabilidad, listar_arquetipos_fiabilidad),
    ("informatica", "ARC-INF-SERVICIO", obtener_arquetipo_informatica, listar_arquetipos_informatica),
    ("informatica", "ARC-INF-GASTO", obtener_arquetipo_informatica, listar_arquetipos_informatica),
    ("juridico", "ARC-JUR-SERVICIO", obtener_arquetipo_juridico, listar_arquetipos_juridico),
    ("juridico", "ARC-JUR-GASTO", obtener_arquetipo_juridico, listar_arquetipos_juridico),
])
def test_obtener_arquetipo_por_id(mod_name, arquetipo_id, obtener_fn, listar_fn):
    """Cada arquetipo se puede obtener por su ID."""
    arq = obtener_fn(arquetipo_id)
    assert arq is not None, f"No se encontró {arquetipo_id} en {mod_name}"
    assert arq.arquetipo_id == arquetipo_id


@pytest.mark.parametrize("mod_name,arquetipo_id,obtener_fn", [
    ("ciencia", "ARC-CIE-SERVICIO", obtener_arquetipo_ciencia),
    ("clinico", "ARC-CLI-SERVICIO", obtener_arquetipo_clinico),
    ("fiabilidad", "ARC-FIA-SERVICIO", obtener_arquetipo_fiabilidad),
    ("informatica", "ARC-INF-SERVICIO", obtener_arquetipo_informatica),
    ("juridico", "ARC-JUR-SERVICIO", obtener_arquetipo_juridico),
])
def test_asiento_generado_cuadra(mod_name, arquetipo_id, obtener_fn):
    """Cada arquetipo genera un asiento cuadrado (debe = haber)."""
    arq = obtener_fn(arquetipo_id)
    assert arq is not None

    datos = {
        "importe_base": Decimal("100.00"),
        "tipo_iva": Decimal("21"),
    }
    asiento = _aplicar_arquetipo_a_lineas(arq, datos)
    assert asiento.cuadra, f"{arquetipo_id} no cuadra: debe={asiento.importe_total_debe}, haber={asiento.importe_total_haber}"
    assert asiento.importe_total_debe == asiento.importe_total_haber
    assert asiento.importe_total_debe == 121  # 100 + 21 IVA


def test_asiento_subvencion_cuadra():
    """La subvención (sin IVA) debe cuadrar: debe=haber=100."""
    arq = obtener_arquetipo_ciencia("ARC-CIE-SUBVENCION")
    datos = {"importe_base": Decimal("100.00"), "tipo_iva": Decimal("0")}
    asiento = _aplicar_arquetipo_a_lineas(arq, datos)
    assert asiento.cuadra
    assert asiento.importe_total_debe == 100
    assert asiento.importe_total_haber == 100


# =============================================================================
# Subdominios IAE registrados en estructura_iae
# =============================================================================

@pytest.mark.parametrize("codigo,nombre_esperado", [
    ("C", "Ciencia / Metaciencia / Replicación"),
    ("L", "Clínico / Seguridad del Paciente"),
    ("F", "Fiabilidad / Postmortem / SRE"),
    ("I", "Informática / Servicios TI"),
    ("J", "Jurídico / Servicios Legales"),
])
def test_subdominios_iae_registrados(codigo, nombre_esperado):
    """Los subdominios C, L, F, I, J están registrados en estructura_iae."""
    sub = obtener_subdominio(codigo)
    assert sub is not None, f"Subdominio {codigo} no registrado"
    assert sub.nombre == nombre_esperado
    assert sub.dominio_codigo == "0"  # Dominio no sujeto IAE


# =============================================================================
# Casos de uso: contabilización end-to-end con núcleo en memoria
# =============================================================================

def _crear_nucleo():
    return NucleoEpistemicoContable()


def test_contabilizar_ciencia():
    nucleo = _crear_nucleo()
    resultado = emitir_operacion_ciencia_contabilizada(
        nucleo=nucleo,
        operacion_id="OP-CIE-001",
        nombre="Servicio de investigación",
        actor_id="parser",
        arquetipo_id="ARC-CIE-SERVICIO",
        importe_base=Decimal("100.00"),
        tipo_iva=Decimal("21"),
    )
    assert resultado.asiento_propuesto.cuadra
    assert resultado.asiento_propuesto.importe_total_debe == resultado.asiento_propuesto.importe_total_haber == 121
    assert resultado.hecho_id.startswith("HE-CIE-")


def test_contabilizar_clinico():
    nucleo = _crear_nucleo()
    resultado = emitir_operacion_clinica_contabilizada(
        nucleo=nucleo,
        operacion_id="OP-CLI-001",
        nombre="Consulta médica",
        actor_id="parser",
        arquetipo_id="ARC-CLI-SERVICIO",
        importe_base=Decimal("200.00"),
        tipo_iva=Decimal("21"),
    )
    assert resultado.asiento_propuesto.cuadra
    assert resultado.asiento_propuesto.importe_total_debe == resultado.asiento_propuesto.importe_total_haber == 242
    assert resultado.hecho_id.startswith("HE-CLI-")


def test_contabilizar_fiabilidad():
    nucleo = _crear_nucleo()
    resultado = emitir_operacion_fiabilidad_contabilizada(
        nucleo=nucleo,
        operacion_id="OP-FIA-001",
        nombre="Postmortem de incidente",
        actor_id="parser",
        arquetipo_id="ARC-FIA-SERVICIO",
        importe_base=Decimal("150.00"),
        tipo_iva=Decimal("21"),
    )
    assert resultado.asiento_propuesto.cuadra
    assert resultado.asiento_propuesto.importe_total_debe == resultado.asiento_propuesto.importe_total_haber == 182
    assert resultado.hecho_id.startswith("HE-FIA-")


def test_contabilizar_informatica():
    nucleo = _crear_nucleo()
    resultado = emitir_operacion_informatica_contabilizada(
        nucleo=nucleo,
        operacion_id="OP-INF-001",
        nombre="Desarrollo de software",
        actor_id="parser",
        arquetipo_id="ARC-INF-SERVICIO",
        importe_base=Decimal("300.00"),
        tipo_iva=Decimal("21"),
    )
    assert resultado.asiento_propuesto.cuadra
    assert resultado.asiento_propuesto.importe_total_debe == resultado.asiento_propuesto.importe_total_haber == 363
    assert resultado.hecho_id.startswith("HE-INF-")


def test_contabilizar_juridico():
    nucleo = _crear_nucleo()
    resultado = emitir_operacion_juridica_contabilizada(
        nucleo=nucleo,
        operacion_id="OP-JUR-001",
        nombre="Asesoría legal",
        actor_id="parser",
        arquetipo_id="ARC-JUR-SERVICIO",
        importe_base=Decimal("500.00"),
        tipo_iva=Decimal("21"),
    )
    assert resultado.asiento_propuesto.cuadra
    assert resultado.asiento_propuesto.importe_total_debe == resultado.asiento_propuesto.importe_total_haber == 605
    assert resultado.hecho_id.startswith("HE-JUR-")


# =============================================================================
# Errores: arquetipo no encontrado
# =============================================================================

def test_error_arquetipo_ciencia_no_encontrado():
    nucleo = _crear_nucleo()
    with pytest.raises(Exception):
        emitir_operacion_ciencia_contabilizada(
            nucleo=nucleo,
            operacion_id="OP-CIE-ERR",
            nombre="Test",
            actor_id="parser",
            arquetipo_id="ARC-CIE-INEXISTENTE",
            importe_base=Decimal("100.00"),
        )


def test_error_arquetipo_clinico_no_encontrado():
    nucleo = _crear_nucleo()
    with pytest.raises(Exception):
        emitir_operacion_clinica_contabilizada(
            nucleo=nucleo,
            operacion_id="OP-CLI-ERR",
            nombre="Test",
            actor_id="parser",
            arquetipo_id="ARC-CLI-INEXISTENTE",
            importe_base=Decimal("100.00"),
        )


# =============================================================================
# Parsers sectoriales (registro en enrutador)
# =============================================================================

@pytest.mark.parametrize("mod_name,cls_path,subdominio,arquetipo_servicio", [
    ("ciencia", "parsers.dominios.ciencia_sectorial:ParserCienciaSectorial", "C", "ARC-CIE-SERVICIO"),
    ("clinico", "parsers.dominios.clinico_sectorial:ParserClinicoSectorial", "L", "ARC-CLI-SERVICIO"),
    ("fiabilidad", "parsers.dominios.fiabilidad_sectorial:ParserFiabilidadSectorial", "F", "ARC-FIA-SERVICIO"),
    ("informatica", "parsers.dominios.informatica_sectorial:ParserInformaticaSectorial", "I", "ARC-INF-SERVICIO"),
    ("juridico", "parsers.dominios.juridico_sectorial:ParserJuridicoSectorial", "J", "ARC-JUR-SERVICIO"),
])
def test_parser_sectorial_atributos(mod_name, cls_path, subdominio, arquetipo_servicio):
    """Cada parser sectorial tiene subdominio_iae y arquetipo de servicio."""
    import importlib
    mod_name_path, attr = cls_path.split(":")
    mod = importlib.import_module(mod_name_path)
    cls = getattr(mod, attr)
    parser = cls()
    assert parser.subdominio_iae == subdominio
    assert arquetipo_servicio in parser.arquetipos.values()
    assert parser.nombre_sector
