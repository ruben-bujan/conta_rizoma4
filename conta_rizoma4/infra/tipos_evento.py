# -*- coding: utf-8 -*-
"""
Registro de tipos de eventos para el outbox bidireccional.

Permite extender el outbox más allá de los asientos contables a otros
tipos de eventos (autorizaciones, reclasificaciones, casos, estado
epistemológico, etc.).

Cada tipo de evento tiene:
  - nombre: identificador único (ej. "autorizacion_otorgada")
  - esquema: jsonschema para validación
  - version_actual: versión del esquema
  - habilitado: si está activo para sincronización
  - handler: función opcional para procesar el evento en el consumidor

Uso:
    from conta_rizoma4.infra.tipos_evento import registro_eventos
    registro_eventos.registrar("autorizacion_otorgada", {...}, version_actual=1)
    registro_eventos.validar(mensaje, "autorizacion_otorgada")
"""

from __future__ import annotations

import logging
from dataclasses import dataclass
from typing import Any, Callable, Optional

from conta_rizoma4.infra.schema_registry import schema_registry

logger = logging.getLogger(__name__)


@dataclass
class TipoEvento:
    """Definición de un tipo de evento sincronizable."""
    nombre: str
    esquema: dict
    version_actual: int
    habilitado: bool = True
    handler: Optional[Callable[[dict, str], bool]] = None
    descripcion: str = ""

    def validar(self, mensaje: dict) -> tuple[bool, Optional[str]]:
        """Valida un mensaje contra el esquema de este tipo de evento."""
        return schema_registry.validar(mensaje, self.nombre, self.version_actual)

    def migrar(self, mensaje: dict) -> dict:
        """Migra un mensaje a la versión actual del esquema."""
        return schema_registry.migrar(mensaje, self.nombre, self.version_actual)


class RegistroTiposEvento:
    """Registro central de tipos de eventos sincronizables."""

    def __init__(self):
        self._tipos: dict[str, TipoEvento] = {}

    def registrar(
        self,
        nombre: str,
        esquema: dict,
        version_actual: int = 1,
        habilitado: bool = True,
        handler: Optional[Callable[[dict, str], bool]] = None,
        descripcion: str = "",
    ) -> None:
        """Registra un nuevo tipo de evento."""
        schema_registry.registrar_esquema(
            nombre, version_actual, esquema, es_actual=True,
        )
        self._tipos[nombre] = TipoEvento(
            nombre=nombre,
            esquema=esquema,
            version_actual=version_actual,
            habilitado=habilitado,
            handler=handler,
            descripcion=descripcion,
        )
        logger.info(
            "Tipo de evento registrado: %s v%d (habilitado=%s)",
            nombre, version_actual, habilitado,
        )

    def obtener(self, nombre: str) -> Optional[TipoEvento]:
        """Obtiene un tipo de evento por nombre."""
        return self._tipos.get(nombre)

    def listar(self) -> list[str]:
        """Lista los nombres de todos los tipos registrados."""
        return list(self._tipos.keys())

    def listar_habilitados(self) -> list[str]:
        """Lista los tipos de evento habilitados."""
        return [n for n, t in self._tipos.items() if t.habilitado]

    def validar(self, nombre: str, mensaje: dict) -> tuple[bool, Optional[str]]:
        """Valida un mensaje contra el esquema de un tipo de evento."""
        tipo = self.obtener(nombre)
        if tipo is None:
            return False, f"Tipo de evento no registrado: {nombre}"
        if not tipo.habilitado:
            return False, f"Tipo de evento deshabilitado: {nombre}"
        return tipo.validar(mensaje)

    def migrar(self, nombre: str, mensaje: dict) -> dict:
        """Migra un mensaje a la versión actual del esquema."""
        tipo = self.obtener(nombre)
        if tipo is None:
            return mensaje
        return tipo.migrar(mensaje)


# Instancia singleton
registro_eventos = RegistroTiposEvento()


# =============================================================================
# Tipos de evento predeterminados
# =============================================================================

ESQUEMA_ASIENTO_CREADO_V1 = {
    "$schema": "http://json-schema.org/draft-07/schema#",
    "title": "AsientoCreado",
    "type": "object",
    "required": ["operacion_id", "hecho_id", "empresa_id", "fecha_contable", "asiento_cuadrado"],
    "properties": {
        "schema_version": {"type": "integer", "minimum": 1},
        "operacion_id": {"type": "string"},
        "hecho_id": {"type": "string"},
        "empresa_id": {"type": "string"},
        "fecha_contable": {"type": "string"},
        "debe_total_centimos": {"type": "integer"},
        "haber_total_centimos": {"type": "integer"},
        "asiento_cuadrado": {"type": "boolean"},
        "linea_cuentas": {"type": "array", "items": {"type": "string"}},
        "subdominio_iae": {"type": ["string", "null"]},
        "tipo_operacion": {"type": ["string", "null"]},
        "origen": {"type": "string"},
        "trace_id": {"type": ["string", "null"]},
        "span_id": {"type": ["string", "null"]},
        "padre_id": {"type": ["string", "null"]},
    },
    "additionalProperties": True,
}

registro_eventos.registrar(
    nombre="asiento_creado",
    esquema=ESQUEMA_ASIENTO_CREADO_V1,
    version_actual=1,
    habilitado=True,
    descripcion="Asiento contable creado en cuenta o rizoma4",
)

ESQUEMA_AUTORIZACION_OTORGADA_V1 = {
    "$schema": "http://json-schema.org/draft-07/schema#",
    "title": "AutorizacionOtorgada",
    "type": "object",
    "required": ["autorizacion_id", "otorgante_id", "tipo_competencia", "objeto_id"],
    "properties": {
        "schema_version": {"type": "integer", "minimum": 1},
        "autorizacion_id": {"type": "string"},
        "otorgante_id": {"type": "string"},
        "beneficiario_id": {"type": ["string", "null"]},
        "tipo_competencia": {"type": "string"},
        "objeto_id": {"type": "string"},
        "fecha_otorgamiento": {"type": "string"},
        "vigente_hasta": {"type": ["string", "null"]},
        "origen": {"type": "string"},
        "trace_id": {"type": ["string", "null"]},
        "span_id": {"type": ["string", "null"]},
        "padre_id": {"type": ["string", "null"]},
    },
    "additionalProperties": True,
}

registro_eventos.registrar(
    nombre="autorizacion_otorgada",
    esquema=ESQUEMA_AUTORIZACION_OTORGADA_V1,
    version_actual=1,
    habilitado=True,
    descripcion="Autorización otorgada entre actores",
)

ESQUEMA_RECLASIFICACION_V1 = {
    "$schema": "http://json-schema.org/draft-07/schema#",
    "title": "Reclasificacion",
    "type": "object",
    "required": ["representacion_id_origen", "representacion_id_destino", "motivo"],
    "properties": {
        "schema_version": {"type": "integer", "minimum": 1},
        "representacion_id_origen": {"type": "string"},
        "representacion_id_destino": {"type": "string"},
        "motivo": {"type": "string"},
        "fecha": {"type": "string"},
        "actor_id": {"type": ["string", "null"]},
        "origen": {"type": "string"},
        "trace_id": {"type": ["string", "null"]},
        "span_id": {"type": ["string", "null"]},
        "padre_id": {"type": ["string", "null"]},
    },
    "additionalProperties": True,
}

registro_eventos.registrar(
    nombre="reclasificacion",
    esquema=ESQUEMA_RECLASIFICACION_V1,
    version_actual=1,
    habilitado=True,
    descripcion="Reclasificación de una representación contable",
)
