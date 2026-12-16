# -*- coding: utf-8 -*-
"""
IAE — Dominios económicos sectoriales para la suite rizomática.
================================================================

Infraestructura para mapear la clasificación IAE (Impuesto sobre Actividades
Económicas, RDL 1175/1990) como eje transversal de dominios y subdominios
económicos, permitiendo particularizar arquetipos contables por sector sin
modificar los 41 arquetipos PGC ni el núcleo existente.

Jerarquía:
  Dominio (Sección IAE: 1ª Empresariales, 2ª Profesionales, 3ª Artísticas, No-sujeto)
    → Subdominio (División IAE, 1 dígito: Construcción, Comercio, Transporte, etc.)
      → Arquetipo sectorial (Grupo/Epígrafe IAE → cuentas PGC existentes)
        → Entidades operativas (Obra, Establecimiento, Contrato, etc.)

Cada arquetipo sectorial genera asientos sobre cuentas PGC ya definidas en la
suite, respetando las especiales contables permitidas para ese tipo de empresa
(ej. cuenta 436 obra ejecutada pendiente de certificar para constructoras).
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Optional


@dataclass(frozen=True)
class DominioIAE:
    """Dominio de nivel 1: Sección del IAE."""

    codigo: str  # "1", "2", "3", "0" (no-sujeto)
    nombre: str
    descripcion: str


@dataclass(frozen=True)
class SubdominioIAE:
    """Subdominio de nivel 2: División del IAE dentro de un dominio."""

    codigo: str  # "5" (Construcción), "6" (Comercio), etc.
    dominio_codigo: str
    nombre: str
    descripcion: str


@dataclass(frozen=True)
class ArquetipoSectorial:
    """Arquetipo contable sectorial sobre cuentas PGC existentes.

    No crea cuentas nuevas. Usa cuentas PGC ya implementadas en la suite
    (430, 400, 600, 700, 4720, 4721, 476, 4750, 570, 436, etc.).
    """

    arquetipo_id: str
    subdominio_codigo: str
    codigo_iae_grupo: Optional[str]  # Grupo IAE de 3 dígitos, si aplica
    codigo_iae_epigrafe: Optional[str]  # Epígrafe IAE de 4 dígitos, si aplica
    nombre: str
    descripcion: str
    cuentas_debe: tuple[str, ...]
    cuentas_haber: tuple[str, ...]
    campos_requeridos: tuple[str, ...]
    requiere_documentacion: bool
    cuenta_especial_nota: Optional[str] = None  # Nota sobre cuenta especial PGC (ej. 436)


# =============================================================================
# Dominios (Secciones IAE)
# =============================================================================

DOMINIOS_IAE: dict[str, DominioIAE] = {
    "1": DominioIAE(
        codigo="1",
        nombre="Actividades Empresariales",
        descripcion="Sección 1ª del IAE: actividades empresariales (ganadería, energía, minería, industria, construcción, comercio, transporte, finanzas, otros servicios)",
    ),
    "2": DominioIAE(
        codigo="2",
        nombre="Actividades Profesionales",
        descripcion="Sección 2ª del IAE: actividades profesionales (solo personas físicas, sin organización empresarial)",
    ),
    "3": DominioIAE(
        codigo="3",
        nombre="Actividades Artísticas",
        descripcion="Sección 3ª del IAE: actividades artísticas",
    ),
    "0": DominioIAE(
        codigo="0",
        nombre="No sujeto IAE",
        descripcion="Actividades no sujetas al IAE (agricultura, ganadería dependiente, forestal, pesquera) pero con contabilidad PGC",
    ),
}


# =============================================================================
# Subdominios (Divisiones IAE) — Sección 1ª Empresariales
# =============================================================================

SUBDOMINIOS_IAE: dict[str, SubdominioIAE] = {
    # División 0 — Ganadería independiente
    "0": SubdominioIAE(
        codigo="0",
        dominio_codigo="1",
        nombre="Ganadería independiente",
        descripcion="División 0 del IAE Sección 1ª",
    ),
    # División 1 — Energía y agua
    "1": SubdominioIAE(
        codigo="1",
        dominio_codigo="1",
        nombre="Energía y agua",
        descripcion="División 1 del IAE Sección 1ª",
    ),
    # División 2 — Extracción y transformación de minerales no energéticos. Industria química
    "2": SubdominioIAE(
        codigo="2",
        dominio_codigo="1",
        nombre="Extracción y transformación de minerales no energéticos. Industria química",
        descripcion="División 2 del IAE Sección 1ª",
    ),
    # División 3 — Industrias transformadoras de los metales. Mecánica de precisión
    "3": SubdominioIAE(
        codigo="3",
        dominio_codigo="1",
        nombre="Industrias transformadoras de los metales. Mecánica de precisión",
        descripcion="División 3 del IAE Sección 1ª",
    ),
    # División 4 — Otras industrias manufactureras
    "4": SubdominioIAE(
        codigo="4",
        dominio_codigo="1",
        nombre="Otras industrias manufactureras",
        descripcion="División 4 del IAE Sección 1ª",
    ),
    # División 5 — Construcción
    "5": SubdominioIAE(
        codigo="5",
        dominio_codigo="1",
        nombre="Construcción",
        descripcion="División 5 del IAE Sección 1ª: edificación y obra civil",
    ),
    # División 6 — Comercio, restaurantes y hospedaje, reparaciones
    "6": SubdominioIAE(
        codigo="6",
        dominio_codigo="1",
        nombre="Comercio, restaurantes y hospedaje, reparaciones",
        descripcion="División 6 del IAE Sección 1ª",
    ),
    # División 7 — Transporte y comunicaciones
    "7": SubdominioIAE(
        codigo="7",
        dominio_codigo="1",
        nombre="Transporte y comunicaciones",
        descripcion="División 7 del IAE Sección 1ª",
    ),
    # División 8 — Instituciones financieras, seguros, servicios prestados a las empresas y alquileres
    "8": SubdominioIAE(
        codigo="8",
        dominio_codigo="1",
        nombre="Instituciones financieras, seguros, servicios prestados a las empresas y alquileres",
        descripcion="División 8 del IAE Sección 1ª",
    ),
    # División 9 — Otros servicios
    "9": SubdominioIAE(
        codigo="9",
        dominio_codigo="1",
        nombre="Otros servicios",
        descripcion="División 9 del IAE Sección 1ª",
    ),
    # Subdominios no-IAE (dominios no económicos con contabilidad PGC)
    "C": SubdominioIAE(
        codigo="C",
        dominio_codigo="0",
        nombre="Ciencia / Metaciencia / Replicación",
        descripcion="Dominio no económico: investigación científica y metaciencia",
    ),
    "L": SubdominioIAE(
        codigo="L",
        dominio_codigo="0",
        nombre="Clínico / Seguridad del Paciente",
        descripcion="Dominio no económico: actividad clínica y sanidad privada",
    ),
    "F": SubdominioIAE(
        codigo="F",
        dominio_codigo="0",
        nombre="Fiabilidad / Postmortem / SRE",
        descripcion="Dominio no económico: fiabilidad de sistemas e incidentes",
    ),
    "I": SubdominioIAE(
        codigo="I",
        dominio_codigo="0",
        nombre="Informática / Servicios TI",
        descripcion="Dominio no económico: servicios informáticos y desarrollo software",
    ),
    "J": SubdominioIAE(
        codigo="J",
        dominio_codigo="0",
        nombre="Jurídico / Servicios Legales",
        descripcion="Dominio no económico: servicios jurídicos y abogacía",
    ),
    "A": SubdominioIAE(
        codigo="A",
        dominio_codigo="0",
        nombre="Agricultura / Sector primario",
        descripcion="Dominio no económico: agricultura, cosechas, subvenciones PAC",
    ),
    "E": SubdominioIAE(
        codigo="E",
        dominio_codigo="0",
        nombre="Educación / Servicios docentes",
        descripcion="Dominio no económico: centros educativos, matrículas, subvenciones educativas",
    ),
    "S": SubdominioIAE(
        codigo="S",
        dominio_codigo="0",
        nombre="Sanidad privada / Servicios sanitarios",
        descripcion="Dominio no económico: clínicas privadas, hospitalización, servicios sanitarios no concertados",
    ),
    "M": SubdominioIAE(
        codigo="M",
        dominio_codigo="0",
        nombre="Inmobiliario / Compraventa y alquiler de inmuebles",
        descripcion="Dominio no económico: inmobiliario, compraventa de inmuebles, comunidades de propietarios",
    ),
    "H": SubdominioIAE(
        codigo="H",
        dominio_codigo="0",
        nombre="Hostelería / Restaurantes y hoteles",
        descripcion="Dominio no económico: restaurantes, hoteles, catering",
    ),
    "G": SubdominioIAE(
        codigo="G",
        dominio_codigo="0",
        nombre="Logística / Almacenamiento y distribución",
        descripcion="Dominio no económico: almacenamiento, distribución, logística integral",
    ),
    "R": SubdominioIAE(
        codigo="R",
        dominio_codigo="0",
        nombre="Energía renovable / Parques eólicos y solares",
        descripcion="Dominio no económico: parques eólicos, solares, autoconsumo",
    ),
    "T": SubdominioIAE(
        codigo="T",
        dominio_codigo="0",
        nombre="Tecnología SaaS / Software como servicio",
        descripcion="Dominio no económico: software como servicio, licencias, cloud computing",
    ),
    "V": SubdominioIAE(
        codigo="V",
        dominio_codigo="0",
        nombre="Consultoría / Servicios empresariales",
        descripcion="Dominio no económico: consultoría empresarial, auditoría, asesoría",
    ),
    "W": SubdominioIAE(
        codigo="W",
        dominio_codigo="0",
        nombre="Turismo / Agencias y operadores turísticos",
        descripcion="Dominio no económico: agencias de viajes, operadores turísticos, guías",
    ),
}


def obtener_dominio(codigo: str) -> Optional[DominioIAE]:
    """Obtiene un dominio IAE por su código."""
    return DOMINIOS_IAE.get(codigo)


def obtener_subdominio(codigo: str) -> Optional[SubdominioIAE]:
    """Obtiene un subdominio IAE por su código de división."""
    return SUBDOMINIOS_IAE.get(codigo)


def listar_subdominios_por_dominio(dominio_codigo: str) -> tuple[SubdominioIAE, ...]:
    """Lista todos los subdominios de un dominio dado."""
    return tuple(
        s for s in SUBDOMINIOS_IAE.values() if s.dominio_codigo == dominio_codigo
    )
