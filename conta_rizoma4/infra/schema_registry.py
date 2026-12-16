# -*- coding: utf-8 -*-
"""
Schema Registry — versionado de esquemas de mensajes del bus.

Permite:
  - Registrar esquemas con versión (jsonschema draft-07)
  - Validar mensajes contra su esquema antes de procesar
  - Migrar mensajes de versiones antiguas a la versión actual
  - Los productores incluyen `schema_version` en cada mensaje

Uso:
    from conta_rizoma4.infra.schema_registry import schema_registry
    schema_registry.registrar_esquema("asiento_creado", 1, {...})
    schema_registry.validar(mensaje, "asiento_creado")
    mensaje_migrado = schema_registry.migrar(mensaje, "asiento_creado")

Los esquemas se almacenan en memoria y pueden persistirse en un archivo JSON.
"""

from __future__ import annotations

import json
import logging
import os
from typing import Any, Optional

try:
    import jsonschema
    HAS_JSONSCHEMA = True
except ImportError:
    HAS_JSONSCHEMA = False

logger = logging.getLogger(__name__)


class SchemaRegistry:
    """Registro de esquemas de mensajes con soporte para versionado y migración."""

    def __init__(self, archivo_esquemas: Optional[str] = None):
        self._esquemas: dict[tuple[str, int], dict] = {}
        self._versiones_actuales: dict[str, int] = {}
        self._archivo = archivo_esquemas
        self._cargar_desde_archivo()

    def _cargar_desde_archivo(self) -> None:
        """Carga esquemas desde un archivo JSON si existe."""
        if not self._archivo or not os.path.exists(self._archivo):
            return
        try:
            with open(self._archivo, "r", encoding="utf-8") as f:
                datos = json.load(f)
            for nombre, versiones in datos.items():
                for v_str, esquema in versiones.items():
                    self.registrar_esquema(nombre, int(v_str), esquema, persistir=False)
        except (json.JSONDecodeError, OSError) as exc:
            logger.warning("No se pudieron cargar esquemas desde %s: %s", self._archivo, exc)

    def guardar_en_archivo(self) -> None:
        """Persiste los esquemas registrados en un archivo JSON."""
        if not self._archivo:
            return
        datos: dict[str, dict] = {}
        for (nombre, version), esquema in self._esquemas.items():
            datos.setdefault(nombre, {})[str(version)] = esquema
        try:
            os.makedirs(os.path.dirname(self._archivo), exist_ok=True)
            with open(self._archivo, "w", encoding="utf-8") as f:
                json.dump(datos, f, indent=2, ensure_ascii=False)
        except OSError as exc:
            logger.warning("No se pudieron guardar esquemas en %s: %s", self._archivo, exc)

    def registrar_esquema(
        self,
        nombre: str,
        version: int,
        esquema: dict,
        persistir: bool = True,
        es_actual: bool = False,
    ) -> None:
        """Registra un esquema para un tipo de mensaje y versión dada."""
        self._esquemas[(nombre, version)] = esquema
        if es_actual or nombre not in self._versiones_actuales:
            self._versiones_actuales[nombre] = version
        if persistir:
            self.guardar_en_archivo()
        logger.info(
            "Esquema registrado: %s v%d (campos=%d)",
            nombre, version, len(esquema.get("properties", {})),
        )

    def obtener_esquema(self, nombre: str, version: Optional[int] = None) -> Optional[dict]:
        """Obtiene un esquema por nombre y versión (o la versión actual si no se especifica)."""
        if version is None:
            version = self._versiones_actuales.get(nombre)
        if version is None:
            return None
        return self._esquemas.get((nombre, version))

    def obtener_version_actual(self, nombre: str) -> Optional[int]:
        """Devuelve la versión actual registrada para un tipo de mensaje."""
        return self._versiones_actuales.get(nombre)

    def validar(
        self,
        mensaje: dict,
        nombre_esquema: str,
        version: Optional[int] = None,
    ) -> tuple[bool, Optional[str]]:
        """Valida un mensaje contra su esquema.

        Devuelve (valido, mensaje_error).
        """
        if not HAS_JSONSCHEMA:
            logger.warning("jsonschema no está instalado; validación omitida")
            return True, None

        esquema = self.obtener_esquema(nombre_esquema, version)
        if esquema is None:
            logger.warning("Esquema no encontrado: %s v%s", nombre_esquema, version)
            return True, None  # No hay esquema; no bloquear

        version_mensaje = mensaje.get("schema_version")
        if version_mensaje is not None and version is not None:
            if int(version_mensaje) != version:
                return False, f"schema_version {version_mensaje} no coincide con {version}"

        try:
            jsonschema.validate(instance=mensaje, schema=esquema)
            return True, None
        except jsonschema.ValidationError as exc:
            return False, str(exc)

    def migrar(
        self,
        mensaje: dict,
        nombre_esquema: str,
        version_objetivo: Optional[int] = None,
    ) -> dict:
        """Intenta migrar un mensaje de una versión antigua a la actual.

        Por defecto solo añade campos faltantes con valores None y copia
        el mensaje. Las migraciones específicas deben registrarse como
        funciones de migración.
        """
        version_actual = mensaje.get("schema_version", 1)
        version_meta = version_objetivo or self.obtener_version_actual(nombre_esquema) or 1

        if version_actual >= version_meta:
            return mensaje

        migrado = dict(mensaje)
        migrado["schema_version"] = version_meta

        # Aplicar funciones de migración registradas si existen
        for v in range(int(version_actual) + 1, int(version_meta) + 1):
            func_name = f"_migrar_{nombre_esquema}_v{v}"
            func = globals().get(func_name)
            if func:
                try:
                    migrado = func(migrado)
                except Exception as exc:  # noqa: BLE001
                    logger.warning("Migración %s falló: %s", func_name, exc)

        return migrado


# Instancia singleton del registro
schema_registry = SchemaRegistry(
    archivo_esquemas=os.environ.get("SCHEMA_REGISTRY_FILE", "config/esquemas.json"),
)


# =============================================================================
# Esquemas predeterminados (v1)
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
    },
    "additionalProperties": True,
}

schema_registry.registrar_esquema("asiento_creado", 1, ESQUEMA_ASIENTO_CREADO_V1, es_actual=True)

# =============================================================================
# Funciones de migración (ejemplo para v2)
# =============================================================================

def _migrar_asiento_creado_v2(mensaje: dict) -> dict:
    """Migración de asiento_creado v1 -> v2: añade campo `linea_cuentas` si falta."""
    if "linea_cuentas" not in mensaje:
        mensaje["linea_cuentas"] = []
    return mensaje

schema_registry.registrar_esquema(
    "asiento_creado",
    2,
    {
        **ESQUEMA_ASIENTO_CREADO_V1,
        "properties": {
            **ESQUEMA_ASIENTO_CREADO_V1["properties"],
            "linea_cuentas": {"type": "array", "items": {"type": "string"}},
        },
    },
    persistir=False,
)

# Registrar función de migración en el espacio de nombres global para que
# schema_registry.migrar() pueda encontrarla
globals()["_migrar_asiento_creado_v2"] = _migrar_asiento_creado_v2
