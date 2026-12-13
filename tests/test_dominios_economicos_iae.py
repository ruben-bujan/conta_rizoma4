# -*- coding: utf-8 -*-
"""
Tests de contabilidad automática para dominios económicos IAE 0, 1, 2, 3, 4, 8, 9.
Verifica arquetipos, casos de uso y flujo end-to-end documento → asiento.
"""

from __future__ import annotations

from datetime import date, datetime
from decimal import Decimal

import pytest

from conta_rizoma4.dominio.casos_uso.obra import (
    _aplicar_arquetipo_a_lineas,
)
from conta_rizoma4.dominio.casos_uso.ganaderia import (
    emitir_operacion_ganaderia_contabilizada,
)
from conta_rizoma4.dominio.casos_uso.energia import (
    emitir_operacion_energia_contabilizada,
)
from conta_rizoma4.dominio.casos_uso.industria_quimica import (
    emitir_operacion_industria_quimica_contabilizada,
)
from conta_rizoma4.dominio.casos_uso.industria_metales import (
    emitir_operacion_industria_metales_contabilizada,
)
from conta_rizoma4.dominio.casos_uso.otras_manufactureras import (
    emitir_operacion_otras_manufactureras_contabilizada,
)
from conta_rizoma4.dominio.casos_uso.finanzas import (
    emitir_operacion_finanzas_contabilizada,
)
from conta_rizoma4.dominio.casos_uso.otros_servicios import (
    emitir_operacion_otros_servicios_contabilizada,
)
from conta_rizoma4.dominio.iae.arquetipos_ganaderia import (
    obtener_arquetipo_ganaderia,
    listar_arquetipos_ganaderia,
)
from conta_rizoma4.dominio.iae.arquetipos_energia import (
    obtener_arquetipo_energia,
    listar_arquetipos_energia,
)
from conta_rizoma4.dominio.iae.arquetipos_industria_quimica import (
    obtener_arquetipo_industria_quimica,
    listar_arquetipos_industria_quimica,
)
from conta_rizoma4.dominio.iae.arquetipos_industria_metales import (
    obtener_arquetipo_industria_metales,
    listar_arquetipos_industria_metales,
)
from conta_rizoma4.dominio.iae.arquetipos_otras_manufactureras import (
    obtener_arquetipo_otras_manufactureras,
    listar_arquetipos_otras_manufactureras,
)
from conta_rizoma4.dominio.iae.arquetipos_finanzas import (
    obtener_arquetipo_finanzas,
    listar_arquetipos_finanzas,
)
from conta_rizoma4.dominio.iae.arquetipos_otros_servicios import (
    obtener_arquetipo_otros_servicios,
    listar_arquetipos_otros_servicios,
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
    ("ganaderia", listar_arquetipos_ganaderia),
    ("energia", listar_arquetipos_energia),
    ("industria_quimica", listar_arquetipos_industria_quimica),
    ("industria_metales", listar_arquetipos_industria_metales),
    ("otras_manufactureras", listar_arquetipos_otras_manufactureras),
    ("finanzas", listar_arquetipos_finanzas),
    ("otros_servicios", listar_arquetipos_otros_servicios),
])
def test_arquetipos_cuadran(mod_name, listar_fn):
    """Cada arquetipo de los 7 dominios económicos debe tener debe y haber."""
    arquetipos = listar_fn()
    assert len(arquetipos) > 0, f"No hay arquetipos para {mod_name}"
    for arq in arquetipos:
        assert arq.cuentas_debe, f"{arq.arquetipo_id} sin cuentas de debe"
        assert arq.cuentas_haber, f"{arq.arquetipo_id} sin cuentas de haber"
        for c in arq.cuentas_debe + arq.cuentas_haber:
            assert c.isdigit() and len(c) in (3, 4), f"Cuenta PGC inválida: {c}"


@pytest.mark.parametrize("mod_name,arquetipo_id,obtener_fn,listar_fn", [
    ("ganaderia", "ARC-GAN-VENTA", obtener_arquetipo_ganaderia, listar_arquetipos_ganaderia),
    ("ganaderia", "ARC-GAN-COMPRA", obtener_arquetipo_ganaderia, listar_arquetipos_ganaderia),
    ("ganaderia", "ARC-GAN-COBRACLIENTE", obtener_arquetipo_ganaderia, listar_arquetipos_ganaderia),
    ("ganaderia", "ARC-GAN-PAGOPROVEEDOR", obtener_arquetipo_ganaderia, listar_arquetipos_ganaderia),
    ("energia", "ARC-ENE-SERVICIO", obtener_arquetipo_energia, listar_arquetipos_energia),
    ("energia", "ARC-ENE-COBRACLIENTE", obtener_arquetipo_energia, listar_arquetipos_energia),
    ("industria_quimica", "ARC-IND-QUIMICA-VENTA", obtener_arquetipo_industria_quimica, listar_arquetipos_industria_quimica),
    ("industria_quimica", "ARC-IND-QUIMICA-COMPRA", obtener_arquetipo_industria_quimica, listar_arquetipos_industria_quimica),
    ("industria_quimica", "ARC-IND-QUIMICA-COBRACLIENTE", obtener_arquetipo_industria_quimica, listar_arquetipos_industria_quimica),
    ("industria_quimica", "ARC-IND-QUIMICA-PAGOPROVEEDOR", obtener_arquetipo_industria_quimica, listar_arquetipos_industria_quimica),
    ("industria_metales", "ARC-IND-METALES-VENTA", obtener_arquetipo_industria_metales, listar_arquetipos_industria_metales),
    ("industria_metales", "ARC-IND-METALES-COMPRA", obtener_arquetipo_industria_metales, listar_arquetipos_industria_metales),
    ("industria_metales", "ARC-IND-METALES-COBRACLIENTE", obtener_arquetipo_industria_metales, listar_arquetipos_industria_metales),
    ("industria_metales", "ARC-IND-METALES-PAGOPROVEEDOR", obtener_arquetipo_industria_metales, listar_arquetipos_industria_metales),
    ("otras_manufactureras", "ARC-OTRAS-VENTA", obtener_arquetipo_otras_manufactureras, listar_arquetipos_otras_manufactureras),
    ("otras_manufactureras", "ARC-OTRAS-COMPRA", obtener_arquetipo_otras_manufactureras, listar_arquetipos_otras_manufactureras),
    ("otras_manufactureras", "ARC-OTRAS-COBRACLIENTE", obtener_arquetipo_otras_manufactureras, listar_arquetipos_otras_manufactureras),
    ("otras_manufactureras", "ARC-OTRAS-PAGOPROVEEDOR", obtener_arquetipo_otras_manufactureras, listar_arquetipos_otras_manufactureras),
    ("finanzas", "ARC-FIN-SERVICIO", obtener_arquetipo_finanzas, listar_arquetipos_finanzas),
    ("finanzas", "ARC-FIN-COBRACLIENTE", obtener_arquetipo_finanzas, listar_arquetipos_finanzas),
    ("otros_servicios", "ARC-OTROS-SERVICIO", obtener_arquetipo_otros_servicios, listar_arquetipos_otros_servicios),
    ("otros_servicios", "ARC-OTROS-COBRACLIENTE", obtener_arquetipo_otros_servicios, listar_arquetipos_otros_servicios),
])
def test_obtener_arquetipo_por_id(mod_name, arquetipo_id, obtener_fn, listar_fn):
    """Cada arquetipo se puede obtener por su ID."""
    arq = obtener_fn(arquetipo_id)
    assert arq is not None, f"No se encontró {arquetipo_id} en {mod_name}"
    assert arq.arquetipo_id == arquetipo_id


@pytest.mark.parametrize("mod_name,arquetipo_id,obtener_fn,expected_total", [
    ("ganaderia", "ARC-GAN-VENTA", obtener_arquetipo_ganaderia, 121),
    ("ganaderia", "ARC-GAN-COMPRA", obtener_arquetipo_ganaderia, 121),
    ("ganaderia", "ARC-GAN-COBRACLIENTE", obtener_arquetipo_ganaderia, 100),
    ("ganaderia", "ARC-GAN-PAGOPROVEEDOR", obtener_arquetipo_ganaderia, 100),
    ("energia", "ARC-ENE-SERVICIO", obtener_arquetipo_energia, 121),
    ("energia", "ARC-ENE-COBRACLIENTE", obtener_arquetipo_energia, 100),
    ("industria_quimica", "ARC-IND-QUIMICA-VENTA", obtener_arquetipo_industria_quimica, 121),
    ("industria_quimica", "ARC-IND-QUIMICA-COMPRA", obtener_arquetipo_industria_quimica, 121),
    ("industria_metales", "ARC-IND-METALES-VENTA", obtener_arquetipo_industria_metales, 121),
    ("industria_metales", "ARC-IND-METALES-COMPRA", obtener_arquetipo_industria_metales, 121),
    ("otras_manufactureras", "ARC-OTRAS-VENTA", obtener_arquetipo_otras_manufactureras, 121),
    ("otras_manufactureras", "ARC-OTRAS-COMPRA", obtener_arquetipo_otras_manufactureras, 121),
    ("finanzas", "ARC-FIN-SERVICIO", obtener_arquetipo_finanzas, 121),
    ("finanzas", "ARC-FIN-COBRACLIENTE", obtener_arquetipo_finanzas, 100),
    ("otros_servicios", "ARC-OTROS-SERVICIO", obtener_arquetipo_otros_servicios, 121),
    ("otros_servicios", "ARC-OTROS-COBRACLIENTE", obtener_arquetipo_otros_servicios, 100),
])
def test_asiento_generado_cuadra(mod_name, arquetipo_id, obtener_fn, expected_total):
    """Cada arquetipo genera un asiento cuadrado (debe = haber)."""
    arq = obtener_fn(arquetipo_id)
    assert arq is not None

    datos = {
        "importe_base": Decimal("100.00"),
        "tipo_iva": Decimal("21"),
    }
    asiento = _aplicar_arquetipo_a_lineas(arq, datos)
    assert asiento.cuadra, f"{arquetipo_id} no cuadra: debe={asiento.importe_total_debe}, haber={asiento.importe_total_haber}"
    assert asiento.importe_total_debe == asiento.importe_total_haber == expected_total


# =============================================================================
# Subdominios IAE registrados en estructura_iae
# =============================================================================

@pytest.mark.parametrize("codigo,nombre_esperado", [
    ("0", "Ganadería independiente"),
    ("1", "Energía y agua"),
    ("2", "Extracción y transformación de minerales no energéticos. Industria química"),
    ("3", "Industrias transformadoras de los metales. Mecánica de precisión"),
    ("4", "Otras industrias manufactureras"),
    ("8", "Instituciones financieras, seguros, servicios prestados a las empresas y alquileres"),
    ("9", "Otros servicios"),
])
def test_subdominios_iae_registrados(codigo, nombre_esperado):
    """Los subdominios 0, 1, 2, 3, 4, 8, 9 están registrados en estructura_iae."""
    sub = obtener_subdominio(codigo)
    assert sub is not None, f"Subdominio {codigo} no registrado"
    assert sub.nombre == nombre_esperado
    assert sub.dominio_codigo == "1"  # Dominio Actividades Empresariales


# =============================================================================
# Casos de uso: contabilización end-to-end con núcleo en memoria
# =============================================================================

def _crear_nucleo():
    return NucleoEpistemicoContable()


def test_contabilizar_ganaderia():
    nucleo = _crear_nucleo()
    resultado = emitir_operacion_ganaderia_contabilizada(
        nucleo=nucleo,
        operacion_id="OP-GAN-001",
        nombre="Venta de ganado",
        actor_id="parser",
        arquetipo_id="ARC-GAN-VENTA",
        importe_base=Decimal("100.00"),
        tipo_iva=Decimal("21"),
    )
    assert resultado.asiento_propuesto.cuadra
    assert resultado.asiento_propuesto.importe_total_debe == resultado.asiento_propuesto.importe_total_haber == 121
    assert resultado.hecho_id.startswith("HE-GAN-")


def test_contabilizar_energia():
    nucleo = _crear_nucleo()
    resultado = emitir_operacion_energia_contabilizada(
        nucleo=nucleo,
        operacion_id="OP-ENE-001",
        nombre="Suministro eléctrico",
        actor_id="parser",
        arquetipo_id="ARC-ENE-SERVICIO",
        importe_base=Decimal("200.00"),
        tipo_iva=Decimal("21"),
    )
    assert resultado.asiento_propuesto.cuadra
    assert resultado.asiento_propuesto.importe_total_debe == resultado.asiento_propuesto.importe_total_haber == 242
    assert resultado.hecho_id.startswith("HE-ENE-")


def test_contabilizar_industria_quimica():
    nucleo = _crear_nucleo()
    resultado = emitir_operacion_industria_quimica_contabilizada(
        nucleo=nucleo,
        operacion_id="OP-IQUI-001",
        nombre="Venta de productos químicos",
        actor_id="parser",
        arquetipo_id="ARC-IND-QUIMICA-VENTA",
        importe_base=Decimal("150.00"),
        tipo_iva=Decimal("21"),
    )
    assert resultado.asiento_propuesto.cuadra
    assert resultado.asiento_propuesto.importe_total_debe == resultado.asiento_propuesto.importe_total_haber == 182
    assert resultado.hecho_id.startswith("HE-IND-QUIMICA-")


def test_contabilizar_industria_metales():
    nucleo = _crear_nucleo()
    resultado = emitir_operacion_industria_metales_contabilizada(
        nucleo=nucleo,
        operacion_id="OP-IMETA-001",
        nombre="Venta de productos metálicos",
        actor_id="parser",
        arquetipo_id="ARC-IND-METALES-VENTA",
        importe_base=Decimal("300.00"),
        tipo_iva=Decimal("21"),
    )
    assert resultado.asiento_propuesto.cuadra
    assert resultado.asiento_propuesto.importe_total_debe == resultado.asiento_propuesto.importe_total_haber == 363
    assert resultado.hecho_id.startswith("HE-IND-METALES-")


def test_contabilizar_otras_manufactureras():
    nucleo = _crear_nucleo()
    resultado = emitir_operacion_otras_manufactureras_contabilizada(
        nucleo=nucleo,
        operacion_id="OP-OTRAS-001",
        nombre="Venta de productos manufacturados",
        actor_id="parser",
        arquetipo_id="ARC-OTRAS-VENTA",
        importe_base=Decimal("400.00"),
        tipo_iva=Decimal("21"),
    )
    assert resultado.asiento_propuesto.cuadra
    assert resultado.asiento_propuesto.importe_total_debe == resultado.asiento_propuesto.importe_total_haber == 484
    assert resultado.hecho_id.startswith("HE-OTRAS-")


def test_contabilizar_finanzas():
    nucleo = _crear_nucleo()
    resultado = emitir_operacion_finanzas_contabilizada(
        nucleo=nucleo,
        operacion_id="OP-FIN-001",
        nombre="Servicio de asesoría financiera",
        actor_id="parser",
        arquetipo_id="ARC-FIN-SERVICIO",
        importe_base=Decimal("500.00"),
        tipo_iva=Decimal("21"),
    )
    assert resultado.asiento_propuesto.cuadra
    assert resultado.asiento_propuesto.importe_total_debe == resultado.asiento_propuesto.importe_total_haber == 605
    assert resultado.hecho_id.startswith("HE-FIN-")


def test_contabilizar_otros_servicios():
    nucleo = _crear_nucleo()
    resultado = emitir_operacion_otros_servicios_contabilizada(
        nucleo=nucleo,
        operacion_id="OP-OTROS-001",
        nombre="Servicio de consultoría",
        actor_id="parser",
        arquetipo_id="ARC-OTROS-SERVICIO",
        importe_base=Decimal("250.00"),
        tipo_iva=Decimal("21"),
    )
    assert resultado.asiento_propuesto.cuadra
    assert resultado.asiento_propuesto.importe_total_debe == resultado.asiento_propuesto.importe_total_haber == 303
    assert resultado.hecho_id.startswith("HE-OTROS-")


# =============================================================================
# Errores: arquetipo no encontrado
# =============================================================================

def test_error_arquetipo_ganaderia_no_encontrado():
    nucleo = _crear_nucleo()
    with pytest.raises(Exception):
        emitir_operacion_ganaderia_contabilizada(
            nucleo=nucleo,
            operacion_id="OP-GAN-ERR",
            nombre="Test",
            actor_id="parser",
            arquetipo_id="ARC-GAN-INEXISTENTE",
            importe_base=Decimal("100.00"),
        )


def test_error_arquetipo_energia_no_encontrado():
    nucleo = _crear_nucleo()
    with pytest.raises(Exception):
        emitir_operacion_energia_contabilizada(
            nucleo=nucleo,
            operacion_id="OP-ENE-ERR",
            nombre="Test",
            actor_id="parser",
            arquetipo_id="ARC-ENE-INEXISTENTE",
            importe_base=Decimal("100.00"),
        )


# =============================================================================
# Parsers sectoriales (registro en enrutador rizoma4)
# =============================================================================

@pytest.mark.parametrize("mod_name,cls_path,subdominio", [
    ("ganaderia", "parsers.dominios.ganaderia_independiente:ParserGanaderiaIndependiente", "0"),
    ("energia", "parsers.dominios.energia_agua:ParserEnergiaAgua", "1"),
    ("industria_quimica", "parsers.dominios.industria_quimica:ParserIndustriaQuimica", "2"),
    ("industria_metales", "parsers.dominios.industria_metales:ParserIndustriaMetales", "3"),
    ("otras_manufactureras", "parsers.dominios.otras_manufactureras:ParserOtrasManufactureras", "4"),
    ("finanzas", "parsers.dominios.finanzas_seguros:ParserFinanzasSeguros", "8"),
    ("otros_servicios", "parsers.dominios.otros_servicios:ParserOtrosServicios", "9"),
])
def test_parser_sectorial_atributos(mod_name, cls_path, subdominio):
    """Cada parser sectorial tiene subdominio_iae correcto y arquetipos registrados."""
    import importlib
    mod_name_path, attr = cls_path.split(":")
    mod = importlib.import_module(mod_name_path)
    cls = getattr(mod, attr)
    parser = cls()
    assert parser.subdominio_iae == subdominio
    assert parser.arquetipos, f"Parser {mod_name} sin arquetipos registrados"
    assert parser.nombre_sector
