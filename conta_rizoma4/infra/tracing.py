# -*- coding: utf-8 -*-
"""
Tracing distribuido para outbox bidireccional.

Provee:
  - Contexto de tracing thread-local con trace_id y span_id
  - Context manager para crear spans (padre → hijo)
  - Inyección de trace_id/span_id en cabeceras de mensajes RabbitMQ
  - Extracción de trace_id/span_id de mensajes recibidos

Uso:
    from conta_rizoma4.infra.tracing import tracing_contexto, obtener_trace_id

    with tracing_contexto("operacion_crear_asiento") as span:
        trace_id = obtener_trace_id()
        # publicar mensaje con trace_id
"""

from __future__ import annotations

import contextvars
import logging
import uuid
from dataclasses import dataclass, field
from typing import Any, Optional

logger = logging.getLogger(__name__)

# Contexto thread-local (async-safe) para tracing
_trace_id_var: contextvars.ContextVar[Optional[str]] = contextvars.ContextVar("trace_id", default=None)
_span_id_var: contextvars.ContextVar[Optional[str]] = contextvars.ContextVar("span_id", default=None)
_padre_id_var: contextvars.ContextVar[Optional[str]] = contextvars.ContextVar("padre_id", default=None)


@dataclass
class TraceContexto:
    """Contexto de trazo para un hilo de ejecución."""
    trace_id: str
    span_id: str
    padre_id: Optional[str] = None

    def a_cabeceras(self) -> dict[str, str]:
        """Devuelve cabeceras para propagar el trazado en mensajes."""
        return {
            "trace_id": self.trace_id,
            "span_id": self.span_id,
            "padre_id": self.padre_id or "",
        }

    @classmethod
    def desde_cabeceras(cls, cabeceras: dict[str, str] | None) -> "TraceContexto":
        """Crea un TraceContexto a partir de cabeceras de mensaje."""
        if not cabeceras:
            return cls(
                trace_id=str(uuid.uuid4()),
                span_id=str(uuid.uuid4()),
            )
        return cls(
            trace_id=cabeceras.get("trace_id") or str(uuid.uuid4()),
            span_id=cabeceras.get("span_id") or str(uuid.uuid4()),
            padre_id=cabeceras.get("padre_id") or None,
        )


class tracing_contexto:
    """Context manager para crear un span de trazado.

    Uso:
        with tracing_contexto("nombre_operacion") as span:
            # código aquí
            print(span.trace_id)
            print(span.span_id)
    """

    def __init__(self, nombre_operacion: str, padre_id: Optional[str] = None):
        self.nombre_operacion = nombre_operacion
        self.padre_id = padre_id
        self._trace_id_anterior: Optional[str] = None
        self._span_id_anterior: Optional[str] = None
        self._padre_id_anterior: Optional[str] = None
        self.trace_id: Optional[str] = None
        self.span_id: Optional[str] = None

    def __enter__(self) -> "TraceContexto":
        # Si hay un trace_id vigente, lo usamos como padre del nuevo span
        padre_id = self.padre_id or obtener_trace_id()
        self.trace_id = obtener_trace_id() or str(uuid.uuid4())
        self.span_id = str(uuid.uuid4())

        # Guardar valores anteriores para restaurar al salir
        self._trace_id_anterior = _trace_id_var.get()
        self._span_id_anterior = _span_id_var.get()
        self._padre_id_anterior = _padre_id_var.get()

        _trace_id_var.set(self.trace_id)
        _span_id_var.set(self.span_id)
        _padre_id_var.set(padre_id)

        logger.debug(
            "Span iniciado: operacion=%s trace_id=%s span_id=%s padre_id=%s",
            self.nombre_operacion, self.trace_id, self.span_id, padre_id,
        )

        return TraceContexto(
            trace_id=self.trace_id,
            span_id=self.span_id,
            padre_id=padre_id,
        )

    def __exit__(self, exc_type, exc_val, exc_tb) -> None:
        _trace_id_var.set(self._trace_id_anterior)
        _span_id_var.set(self._span_id_anterior)
        _padre_id_var.set(self._padre_id_anterior)
        if exc_type:
            logger.error(
                "Span terminó con error: operacion=%s trace_id=%s error=%s",
                self.nombre_operacion, self.trace_id, exc_val,
            )


def obtener_trace_id() -> Optional[str]:
    """Devuelve el trace_id del contexto actual."""
    return _trace_id_var.get()


def obtener_span_id() -> Optional[str]:
    """Devuelve el span_id del contexto actual."""
    return _span_id_var.get()


def obtener_padre_id() -> Optional[str]:
    """Devuelve el padre_id del contexto actual."""
    return _padre_id_var.get()


def establecer_trace_id(trace_id: str) -> None:
    """Establece el trace_id manualmente (útil para tests)."""
    _trace_id_var.set(trace_id)


def mensaje_con_trazado(mensaje: dict) -> dict:
    """Añade trace_id y span_id al mensaje si no los tiene."""
    if "trace_id" not in mensaje or not mensaje["trace_id"]:
        mensaje["trace_id"] = obtener_trace_id() or str(uuid.uuid4())
    if "span_id" not in mensaje or not mensaje["span_id"]:
        mensaje["span_id"] = obtener_span_id() or str(uuid.uuid4())
    if "padre_id" not in mensaje:
        mensaje["padre_id"] = obtener_padre_id() or ""
    return mensaje
