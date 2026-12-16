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
from conta_rizoma4.dominio.casos_uso.agricultura import (
    emitir_operacion_agricultura_contabilizada,
)
from conta_rizoma4.dominio.casos_uso.educacion import (
    emitir_operacion_educacion_contabilizada,
)
from conta_rizoma4.dominio.iae.arquetipos_agricultura import (
    obtener_arquetipo_agricultura,
    listar_arquetipos_agricultura,
)
from conta_rizoma4.dominio.iae.arquetipos_educacion import (
    obtener_arquetipo_educacion,
    listar_arquetipos_educacion,
)
from conta_rizoma4.dominio.casos_uso.sanidad_privada import (
    emitir_operacion_sanidad_privada_contabilizada,
)
from conta_rizoma4.dominio.casos_uso.inmobiliario import (
    emitir_operacion_inmobiliario_contabilizada,
)
from conta_rizoma4.dominio.iae.arquetipos_sanidad_privada import (
    obtener_arquetipo_sanidad_privada,
    listar_arquetipos_sanidad_privada,
)
from conta_rizoma4.dominio.iae.arquetipos_inmobiliario import (
    obtener_arquetipo_inmobiliario,
    listar_arquetipos_inmobiliario,
)
from conta_rizoma4.dominio.casos_uso.hosteleria import (
    emitir_operacion_hosteleria_contabilizada,
)
from conta_rizoma4.dominio.iae.arquetipos_hosteleria import (
    obtener_arquetipo_hosteleria,
    listar_arquetipos_hosteleria,
)
from conta_rizoma4.dominio.casos_uso.logistica import (
    emitir_operacion_logistica_contabilizada,
)
from conta_rizoma4.dominio.iae.arquetipos_logistica import (
    obtener_arquetipo_logistica,
    listar_arquetipos_logistica,
)
from conta_rizoma4.dominio.casos_uso.energia_renovable import (
    emitir_operacion_energia_renovable_contabilizada,
)
from conta_rizoma4.dominio.iae.arquetipos_energia_renovable import (
    obtener_arquetipo_energia_renovable,
    listar_arquetipos_energia_renovable,
)
from conta_rizoma4.dominio.casos_uso.tecnologia_saas import (
    emitir_operacion_tecnologia_saas_contabilizada,
)
from conta_rizoma4.dominio.iae.arquetipos_tecnologia_saas import (
    obtener_arquetipo_tecnologia_saas,
    listar_arquetipos_tecnologia_saas,
)
from conta_rizoma4.dominio.casos_uso.consultoria import (
    emitir_operacion_consultoria_contabilizada,
)
from conta_rizoma4.dominio.iae.arquetipos_consultoria import (
    obtener_arquetipo_consultoria,
    listar_arquetipos_consultoria,
)
from conta_rizoma4.dominio.casos_uso.turismo import (
    emitir_operacion_turismo_contabilizada,
)
from conta_rizoma4.dominio.iae.arquetipos_turismo import (
    obtener_arquetipo_turismo,
    listar_arquetipos_turismo,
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
    ("agricultura", listar_arquetipos_agricultura),
    ("educacion", listar_arquetipos_educacion),
    ("sanidad_privada", listar_arquetipos_sanidad_privada),
    ("inmobiliario", listar_arquetipos_inmobiliario),
    ("hosteleria", listar_arquetipos_hosteleria),
    ("logistica", listar_arquetipos_logistica),
    ("energia_renovable", listar_arquetipos_energia_renovable),
    ("tecnologia_saas", listar_arquetipos_tecnologia_saas),
    ("consultoria", listar_arquetipos_consultoria),
    ("turismo", listar_arquetipos_turismo),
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
    ("agricultura", "ARC-AGR-SERVICIO", obtener_arquetipo_agricultura, listar_arquetipos_agricultura),
    ("agricultura", "ARC-AGR-GASTO", obtener_arquetipo_agricultura, listar_arquetipos_agricultura),
    ("agricultura", "ARC-AGR-SUBVENCION", obtener_arquetipo_agricultura, listar_arquetipos_agricultura),
    ("educacion", "ARC-EDU-MATRICULA", obtener_arquetipo_educacion, listar_arquetipos_educacion),
    ("educacion", "ARC-EDU-GASTO", obtener_arquetipo_educacion, listar_arquetipos_educacion),
    ("educacion", "ARC-EDU-SUBVENCION", obtener_arquetipo_educacion, listar_arquetipos_educacion),
    ("sanidad_privada", "ARC-SAN-HOSPITALIZACION", obtener_arquetipo_sanidad_privada, listar_arquetipos_sanidad_privada),
    ("sanidad_privada", "ARC-SAN-GASTO", obtener_arquetipo_sanidad_privada, listar_arquetipos_sanidad_privada),
    ("sanidad_privada", "ARC-SAN-SUBVENCION", obtener_arquetipo_sanidad_privada, listar_arquetipos_sanidad_privada),
    ("inmobiliario", "ARC-INM-ALQUILER", obtener_arquetipo_inmobiliario, listar_arquetipos_inmobiliario),
    ("inmobiliario", "ARC-INM-GASTO", obtener_arquetipo_inmobiliario, listar_arquetipos_inmobiliario),
    ("inmobiliario", "ARC-INM-COMPRAVENTA", obtener_arquetipo_inmobiliario, listar_arquetipos_inmobiliario),
    ("hosteleria", "ARC-HOS-ALOJAMIENTO", obtener_arquetipo_hosteleria, listar_arquetipos_hosteleria),
    ("hosteleria", "ARC-HOS-RESTAURACION", obtener_arquetipo_hosteleria, listar_arquetipos_hosteleria),
    ("hosteleria", "ARC-HOS-GASTO", obtener_arquetipo_hosteleria, listar_arquetipos_hosteleria),
    ("logistica", "ARC-LOG-ALMACEN", obtener_arquetipo_logistica, listar_arquetipos_logistica),
    ("logistica", "ARC-LOG-TRANSPORTE", obtener_arquetipo_logistica, listar_arquetipos_logistica),
    ("logistica", "ARC-LOG-GASTO", obtener_arquetipo_logistica, listar_arquetipos_logistica),
    ("energia_renovable", "ARC-REN-ENERGIA", obtener_arquetipo_energia_renovable, listar_arquetipos_energia_renovable),
    ("energia_renovable", "ARC-REN-INMOBILIZADO", obtener_arquetipo_energia_renovable, listar_arquetipos_energia_renovable),
    ("energia_renovable", "ARC-REN-MANTENIMIENTO", obtener_arquetipo_energia_renovable, listar_arquetipos_energia_renovable),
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
    ("agricultura", "ARC-AGR-SERVICIO", obtener_arquetipo_agricultura),
    ("educacion", "ARC-EDU-MATRICULA", obtener_arquetipo_educacion),
    ("sanidad_privada", "ARC-SAN-HOSPITALIZACION", obtener_arquetipo_sanidad_privada),
    ("inmobiliario", "ARC-INM-ALQUILER", obtener_arquetipo_inmobiliario),
    ("hosteleria", "ARC-HOS-ALOJAMIENTO", obtener_arquetipo_hosteleria),
    ("logistica", "ARC-LOG-ALMACEN", obtener_arquetipo_logistica),
    ("energia_renovable", "ARC-REN-ENERGIA", obtener_arquetipo_energia_renovable),
    ("tecnologia_saas", "ARC-SAA-SUSCRIPCION", obtener_arquetipo_tecnologia_saas),
    ("consultoria", "ARC-CON-ASESORIA", obtener_arquetipo_consultoria),
    ("turismo", "ARC-TUR-PAQUETE", obtener_arquetipo_turismo),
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
    ("A", "Agricultura / Sector primario"),
    ("E", "Educación / Servicios docentes"),
    ("S", "Sanidad privada / Servicios sanitarios"),
    ("M", "Inmobiliario / Compraventa y alquiler de inmuebles"),
    ("H", "Hostelería / Restaurantes y hoteles"),
    ("G", "Logística / Almacenamiento y distribución"),
    ("R", "Energía renovable / Parques eólicos y solares"),
    ("T", "Tecnología SaaS / Software como servicio"),
    ("V", "Consultoría / Servicios empresariales"),
    ("W", "Turismo / Agencias y operadores turísticos"),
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


def test_contabilizar_agricultura():
    nucleo = _crear_nucleo()
    resultado = emitir_operacion_agricultura_contabilizada(
        nucleo=nucleo,
        operacion_id="OP-AGR-001",
        nombre="Servicio de laboreo y cosecha",
        actor_id="parser",
        arquetipo_id="ARC-AGR-SERVICIO",
        importe_base=Decimal("400.00"),
        tipo_iva=Decimal("21"),
    )
    assert resultado.asiento_propuesto.cuadra
    assert resultado.asiento_propuesto.importe_total_debe == resultado.asiento_propuesto.importe_total_haber == 484
    assert resultado.hecho_id.startswith("HE-AGR-")


def test_contabilizar_educacion():
    nucleo = _crear_nucleo()
    resultado = emitir_operacion_educacion_contabilizada(
        nucleo=nucleo,
        operacion_id="OP-EDU-001",
    nombre="Matrícula curso de formación",
    actor_id="parser",
    arquetipo_id="ARC-EDU-MATRICULA",
    importe_base=Decimal("200.00"),
    tipo_iva=Decimal("21"),
)
    assert resultado.asiento_propuesto.cuadra
    assert resultado.asiento_propuesto.importe_total_debe == resultado.asiento_propuesto.importe_total_haber == 242
    assert resultado.hecho_id.startswith("HE-EDU-")


def test_contabilizar_sanidad_privada():
    nucleo = _crear_nucleo()
    resultado = emitir_operacion_sanidad_privada_contabilizada(
        nucleo=nucleo,
        operacion_id="OP-SAN-001",
        nombre="Hospitalización paciente",
        actor_id="parser",
        arquetipo_id="ARC-SAN-HOSPITALIZACION",
        importe_base=Decimal("400.00"),
        tipo_iva=Decimal("21"),
    )
    assert resultado.asiento_propuesto.cuadra
    assert resultado.asiento_propuesto.importe_total_debe == resultado.asiento_propuesto.importe_total_haber == 484
    assert resultado.hecho_id.startswith("HE-SAN-")


def test_contabilizar_inmobiliario():
    nucleo = _crear_nucleo()
    resultado = emitir_operacion_inmobiliario_contabilizada(
        nucleo=nucleo,
        operacion_id="OP-INM-001",
        nombre="Alquiler local comercial",
        actor_id="parser",
        arquetipo_id="ARC-INM-ALQUILER",
        importe_base=Decimal("800.00"),
        tipo_iva=Decimal("21"),
    )
    assert resultado.asiento_propuesto.cuadra
    assert resultado.asiento_propuesto.importe_total_debe == resultado.asiento_propuesto.importe_total_haber == 968
    assert resultado.hecho_id.startswith("HE-INM-")


def test_contabilizar_hosteleria():
    nucleo = _crear_nucleo()
    resultado = emitir_operacion_hosteleria_contabilizada(
        nucleo=nucleo,
        operacion_id="OP-HOS-001",
        nombre="Cena en restaurante",
        actor_id="parser",
        arquetipo_id="ARC-HOS-RESTAURACION",
        importe_base=Decimal("120.00"),
        tipo_iva=Decimal("21"),
    )
    assert resultado.asiento_propuesto.cuadra
    assert resultado.asiento_propuesto.importe_total_debe == resultado.asiento_propuesto.importe_total_haber == 145
    assert resultado.hecho_id.startswith("HE-HOS-")


def test_contabilizar_logistica():
    nucleo = _crear_nucleo()
    resultado = emitir_operacion_logistica_contabilizada(
        nucleo=nucleo,
        operacion_id="OP-LOG-001",
        nombre="Almacenamiento y distribución mercancías",
        actor_id="parser",
        arquetipo_id="ARC-LOG-ALMACEN",
        importe_base=Decimal("600.00"),
        tipo_iva=Decimal("21"),
    )
    assert resultado.asiento_propuesto.cuadra
    assert resultado.asiento_propuesto.importe_total_debe == resultado.asiento_propuesto.importe_total_haber == 726
    assert resultado.hecho_id.startswith("HE-LOG-")


def test_contabilizar_energia_renovable():
    nucleo = _crear_nucleo()
    resultado = emitir_operacion_energia_renovable_contabilizada(
        nucleo=nucleo,
        operacion_id="OP-REN-001",
        nombre="Venta de energía solar",
        actor_id="parser",
        arquetipo_id="ARC-REN-ENERGIA",
        importe_base=Decimal("500.00"),
        tipo_iva=Decimal("21"),
    )
    assert resultado.asiento_propuesto.cuadra
    assert resultado.asiento_propuesto.importe_total_debe == resultado.asiento_propuesto.importe_total_haber == 605
    assert resultado.hecho_id.startswith("HE-REN-")


def test_contabilizar_tecnologia_saas():
    nucleo = _crear_nucleo()
    resultado = emitir_operacion_tecnologia_saas_contabilizada(
        nucleo=nucleo,
        operacion_id="OP-SAA-001",
        nombre="Suscripción SaaS anual",
        actor_id="parser",
        arquetipo_id="ARC-SAA-SUSCRIPCION",
        importe_base=Decimal("300.00"),
        tipo_iva=Decimal("21"),
    )
    assert resultado.asiento_propuesto.cuadra
    assert resultado.asiento_propuesto.importe_total_debe == resultado.asiento_propuesto.importe_total_haber == 363
    assert resultado.hecho_id.startswith("HE-SAA-")


def test_contabilizar_consultoria():
    nucleo = _crear_nucleo()
    resultado = emitir_operacion_consultoria_contabilizada(
        nucleo=nucleo,
        operacion_id="OP-CON-001",
    nombre="Informe de auditoría empresarial",
    actor_id="parser",
    arquetipo_id="ARC-CON-ASESORIA",
    importe_base=Decimal("700.00"),
    tipo_iva=Decimal("21"),
)
    assert resultado.asiento_propuesto.cuadra
    assert resultado.asiento_propuesto.importe_total_debe == resultado.asiento_propuesto.importe_total_haber == 847
    assert resultado.hecho_id.startswith("HE-CON-")


def test_contabilizar_turismo():
    nucleo = _crear_nucleo()
    resultado = emitir_operacion_turismo_contabilizada(
        nucleo=nucleo,
        operacion_id="OP-TUR-001",
        nombre="Paquete turístico Europa",
        actor_id="parser",
        arquetipo_id="ARC-TUR-PAQUETE",
        importe_base=Decimal("400.00"),
        tipo_iva=Decimal("21"),
    )
    assert resultado.asiento_propuesto.cuadra
    assert resultado.asiento_propuesto.importe_total_debe == resultado.asiento_propuesto.importe_total_haber == 484
    assert resultado.hecho_id.startswith("HE-TUR-")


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
    ("agricultura", "parsers.dominios.agricultura:ParserAgriculturaSectorial", "A", "ARC-AGR-SERVICIO"),
    ("educacion", "parsers.dominios.educacion:ParserEducacionSectorial", "E", "ARC-EDU-MATRICULA"),
    ("sanidad_privada", "parsers.dominios.sanidad_privada:ParserSanidadPrivadaSectorial", "S", "ARC-SAN-HOSPITALIZACION"),
    ("inmobiliario", "parsers.dominios.inmobiliario:ParserInmobiliarioSectorial", "M", "ARC-INM-ALQUILER"),
    ("hosteleria", "parsers.dominios.hosteleria:ParserHosteleriaSectorial", "H", "ARC-HOS-RESTAURACION"),
    ("logistica", "parsers.dominios.logistica:ParserLogisticaSectorial", "G", "ARC-LOG-ALMACEN"),
    ("energia_renovable", "parsers.dominios.energia_renovable:ParserEnergiaRenovableSectorial", "R", "ARC-REN-ENERGIA"),
    ("tecnologia_saas", "parsers.dominios.tecnologia_saas:ParserTecnologiaSaaSSectorial", "T", "ARC-SAA-SUSCRIPCION"),
    ("consultoria", "parsers.dominios.consultoria:ParserConsultoriaSectorial", "V", "ARC-CON-ASESORIA"),
    ("turismo", "parsers.dominios.turismo:ParserTurismoSectorial", "W", "ARC-TUR-PAQUETE"),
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


# =============================================================================
# Errores: arquetipo no encontrado (educación)
# =============================================================================


def test_error_arquetipo_educacion_no_encontrado():
    nucleo = _crear_nucleo()
    with pytest.raises(Exception):
        emitir_operacion_educacion_contabilizada(
            nucleo=nucleo,
            operacion_id="OP-EDU-ERR",
            nombre="Test",
            actor_id="parser",
            arquetipo_id="ARC-EDU-INEXISTENTE",
            importe_base=Decimal("100.00"),
        )


# =============================================================================
# Errores: arquetipo no encontrado (agricultura)
# =============================================================================


def test_error_arquetipo_agricultura_no_encontrado():
    nucleo = _crear_nucleo()
    with pytest.raises(Exception):
        emitir_operacion_agricultura_contabilizada(
            nucleo=nucleo,
            operacion_id="OP-AGR-ERR",
            nombre="Test",
            actor_id="parser",
            arquetipo_id="ARC-AGR-INEXISTENTE",
            importe_base=Decimal("100.00"),
        )


def test_error_arquetipo_sanidad_privada_no_encontrado():
    nucleo = _crear_nucleo()
    with pytest.raises(Exception):
        emitir_operacion_sanidad_privada_contabilizada(
            nucleo=nucleo,
            operacion_id="OP-SAN-ERR",
            nombre="Test",
            actor_id="parser",
            arquetipo_id="ARC-SAN-INEXISTENTE",
            importe_base=Decimal("100.00"),
        )


def test_error_arquetipo_inmobiliario_no_encontrado():
    nucleo = _crear_nucleo()
    with pytest.raises(Exception):
        emitir_operacion_inmobiliario_contabilizada(
            nucleo=nucleo,
            operacion_id="OP-INM-ERR",
            nombre="Test",
            actor_id="parser",
            arquetipo_id="ARC-INM-INEXISTENTE",
            importe_base=Decimal("100.00"),
        )


def test_error_arquetipo_hosteleria_no_encontrado():
    nucleo = _crear_nucleo()
    with pytest.raises(Exception):
        emitir_operacion_hosteleria_contabilizada(
            nucleo=nucleo,
            operacion_id="OP-HOS-ERR",
            nombre="Test",
            actor_id="parser",
            arquetipo_id="ARC-HOS-INEXISTENTE",
            importe_base=Decimal("100.00"),
        )


def test_error_arquetipo_logistica_no_encontrado():
    nucleo = _crear_nucleo()
    with pytest.raises(Exception):
        emitir_operacion_logistica_contabilizada(
            nucleo=nucleo,
            operacion_id="OP-LOG-ERR",
            nombre="Test",
            actor_id="parser",
            arquetipo_id="ARC-LOG-INEXISTENTE",
            importe_base=Decimal("100.00"),
        )


def test_error_arquetipo_energia_renovable_no_encontrado():
    nucleo = _crear_nucleo()
    with pytest.raises(Exception):
        emitir_operacion_energia_renovable_contabilizada(
            nucleo=nucleo,
            operacion_id="OP-REN-ERR",
            nombre="Test",
            actor_id="parser",
            arquetipo_id="ARC-REN-INEXISTENTE",
            importe_base=Decimal("100.00"),
        )


def test_error_arquetipo_tecnologia_saas_no_encontrado():
    nucleo = _crear_nucleo()
    with pytest.raises(Exception):
        emitir_operacion_tecnologia_saas_contabilizada(
            nucleo=nucleo,
            operacion_id="OP-SAA-ERR",
            nombre="Test",
            actor_id="parser",
            arquetipo_id="ARC-SAA-INEXISTENTE",
            importe_base=Decimal("100.00"),
        )


def test_error_arquetipo_consultoria_no_encontrado():
    nucleo = _crear_nucleo()
    with pytest.raises(Exception):
        emitir_operacion_consultoria_contabilizada(
            nucleo=nucleo,
            operacion_id="OP-CON-ERR",
            nombre="Test",
            actor_id="parser",
            arquetipo_id="ARC-CON-INEXISTENTE",
            importe_base=Decimal("100.00"),
        )


def test_error_arquetipo_turismo_no_encontrado():
    nucleo = _crear_nucleo()
    with pytest.raises(Exception):
        emitir_operacion_turismo_contabilizada(
            nucleo=nucleo,
            operacion_id="OP-TUR-ERR",
            nombre="Test",
            actor_id="parser",
            arquetipo_id="ARC-TUR-INEXISTENTE",
            importe_base=Decimal("100.00"),
        )
