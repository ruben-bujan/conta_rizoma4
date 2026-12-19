# -*- coding: utf-8 -*-
"""
Bus de mensajes compartido — RabbitMQ.

Provee dos funciones:
    publicar_evento(cola, mensaje, idempotency_key)  -> publica a una cola
    consumir_eventos(cola, callback, prefetch=1)     -> consume una cola
    configurar_dlx_y_dlq(cola)                       -> configura DLX y cola DLQ
    consumir_dlq(dlq_cola, callback)                 -> consume la cola DLQ

Ambos servicios (conta-rizoma4 y rizoma4) usan este mismo módulo para
garantizar que el formato de los mensajes sea compatible.

Soporte de trazado distribuido (Extensión 5):
    - trace_id y span_id viajan en las cabeceras de RabbitMQ
    - Los mensajes incluyen trace_id/span_id en su payload

Variables de entorno:
    RABBITMQ_HOST (default: localhost)
    RABBITMQ_PORT (default: 5672)
    RABBITMQ_USER (default: guest)
    RABBITMQ_PASS (default: guest)
"""

from __future__ import annotations

import json
import logging
import os
from typing import Any, Callable

import pika

from conta_rizoma4.infra.tracing import (
    TraceContexto,
    mensaje_con_trazado,
    obtener_padre_id,
    obtener_span_id,
    obtener_trace_id,
)

logger = logging.getLogger(__name__)

RABBITMQ_HOST = os.environ.get("RABBITMQ_HOST", "localhost")
RABBITMQ_PORT = int(os.environ.get("RABBITMQ_PORT", "5672"))
RABBITMQ_USER = os.environ.get("RABBITMQ_USER", "guest")
RABBITMQ_PASS = os.environ.get("RABBITMQ_PASS", "guest")


def _conexion():
    credenciales = pika.PlainCredentials(RABBITMQ_USER, RABBITMQ_PASS)
    parametros = pika.ConnectionParameters(
        host=RABBITMQ_HOST,
        port=RABBITMQ_PORT,
        credentials=credenciales,
        heartbeat=60,
        blocked_connection_timeout=300,
    )
    return pika.BlockingConnection(parametros)


def publicar_evento(cola: str, mensaje: dict, idempotency_key: str | None = None) -> None:
    """Publica un mensaje en una cola de RabbitMQ.

    El mensaje se publica como persistent (delivery_mode=2) para que
    sobreviva a reinicios del broker.

    Incluye trace_id y span_id en las cabeceras para trazado distribuido.
    """
    conexion = _conexion()
    try:
        canal = conexion.channel()
        canal.queue_declare(queue=cola, durable=True)

        # Añadir trazado al mensaje
        mensaje = mensaje_con_trazado(mensaje)
        trace_id = mensaje.get("trace_id", "")
        span_id = mensaje.get("span_id", "")
        padre_id = mensaje.get("padre_id", "")

        propiedades = pika.BasicProperties(
            delivery_mode=2,  # persistente
            headers={
                "idempotency_key": idempotency_key or "",
                "trace_id": trace_id or "",
                "span_id": span_id or "",
                "padre_id": padre_id or "",
            },
        )
        canal.basic_publish(
            exchange="",
            routing_key=cola,
            body=json.dumps(mensaje, ensure_ascii=False),
            properties=propiedades,
        )
        logger.debug(
            "Evento publicado en cola %s: trace_id=%s span_id=%s",
            cola, trace_id, span_id,
        )
    finally:
        conexion.close()


def configurar_dlx_y_dlq(cola: str) -> str:
    """Configura un Dead Letter Exchange y una cola DLQ para la cola dada.

    Crea:
    - Un exchange fanout llamado `<cola>.dlx`
    - Una cola llamada `<cola>.dlq` vinculada a ese exchange
    - Configura la cola principal con argumentos x-dead-letter-exchange
      y x-dead-letter-routing-key para que los mensajes rechazados
      (nack con requeue=False) vayan a la DLQ.

    Devuelve el nombre de la cola DLQ creada.
    """
    dlx_name = f"{cola}.dlx"
    dlq_name = f"{cola}.dlq"

    conexion = _conexion()
    try:
        canal = conexion.channel()

        # Declarar DLX (fanout)
        canal.exchange_declare(exchange=dlx_name, exchange_type="fanout", durable=True)

        # Declarar cola DLQ
        canal.queue_declare(queue=dlq_name, durable=True)

        # Vincular DLQ al DLX
        canal.queue_bind(queue=dlq_name, exchange=dlx_name)

        # Configurar cola principal con argumentos de dead-letter
        canal.queue_declare(
            queue=cola,
            durable=True,
            arguments={
                "x-dead-letter-exchange": dlx_name,
                "x-dead-letter-routing-key": dlq_name,
            },
        )

        logger.info(
            "DLQ configurada: cola=%s, dlx=%s, dlq=%s", cola, dlx_name, dlq_name,
        )
        return dlq_name
    finally:
        conexion.close()


def consumir_eventos(
    cola: str,
    callback: Callable[[dict, str], bool],
    prefetch: int = 1,
    usar_dlq: bool = False,
) -> None:
    """Consume eventos de una cola de RabbitMQ.

    `callback(mensaje, idempotency_key)` debe devolver True si el mensaje
    se procesó correctamente (se hará ack), False si debe reencolarse.

    Si `usar_dlq` es True, se configura un Dead Letter Exchange y una cola
    DLQ para capturar mensajes que fallen repetidamente.

    El contexto de trazado (trace_id/span_id) se extrae de las cabeceras
    y se establece en el contexto thread-local antes de llamar al callback.
    """
    if usar_dlq:
        configurar_dlx_y_dlq(cola)

    conexion = _conexion()
    try:
        canal = conexion.channel()
        if not usar_dlq:
            canal.queue_declare(queue=cola, durable=True)
        canal.basic_qos(prefetch_count=prefetch)

        def _on_message(ch, method, properties, body):
            try:
                mensaje = json.loads(body)
            except json.JSONDecodeError:
                logger.error("Mensaje no es JSON válido: %s", body[:200])
                ch.basic_nack(delivery_tag=method.delivery_tag, requeue=False)
                return

            # Extraer trazado de las cabeceras y establecer en contexto
            cabeceras = properties.headers or {}
            trace_id = cabeceras.get("trace_id")
            span_id = cabeceras.get("span_id")
            padre_id = cabeceras.get("padre_id")
            mensaje["trace_id"] = trace_id
            mensaje["span_id"] = span_id
            mensaje["padre_id"] = padre_id

            # Establecer contexto de trazado para los logs del callback
            token_trace = None
            token_span = None
            token_padre = None
            if trace_id:
                token_trace = _trace_id_var.set(trace_id)
            if span_id:
                token_span = _span_id_var.set(span_id)
            if padre_id:
                token_padre = _padre_id_var.set(padre_id)

            idempotency_key = (
                propiedades.headers.get("idempotency_key")
                if propiedades and propiedades.headers
                else None
            )

            try:
                ok = callback(mensaje, idempotency_key or "")
                if ok:
                    ch.basic_ack(delivery_tag=method.delivery_tag)
                else:
                    ch.basic_nack(delivery_tag=method.delivery_tag, requeue=True)
            except Exception as exc:  # noqa: BLE001
                logger.error("Error procesando mensaje: %s", exc)
                ch.basic_nack(delivery_tag=method.delivery_tag, requeue=True)
            finally:
                # Restaurar contexto anterior
                if token_trace is not None:
                    _trace_id_var.reset(token_trace)
                if token_span is not None:
                    _span_id_var.reset(token_span)
                if token_padre is not None:
                    _padre_id_var.reset(token_padre)

        canal.basic_consume(queue=cola, on_message_callback=_on_message)
        logger.info("Consumiendo cola %s (prefetch=%d, dlq=%s)", cola, prefetch, usar_dlq)
        canal.start_consuming()
    except KeyboardInterrupt:
        canal.stop_consuming()
    finally:
        conexion.close()


def consumir_dlq(
    dlq_cola: str,
    callback: Callable[[dict, str, str], bool],
    prefetch: int = 1,
) -> None:
    """Consume mensajes de la cola DLQ para reprocesamiento manual o automático.

    `callback(mensaje, idempotency_key, motivo_rechazo)` debe devolver True
    si el mensaje se reprocesó correctamente.
    """
    conexion = _conexion()
    try:
        canal = conexion.channel()
        canal.queue_declare(queue=dlq_cola, durable=True)
        canal.basic_qos(prefetch_count=prefetch)

        def _on_message(ch, method, properties, body):
            try:
                mensaje = json.loads(body)
            except json.JSONDecodeError:
                logger.error("Mensaje DLQ no es JSON válido: %s", body[:200])
                ch.basic_nack(delivery_tag=method.delivery_tag, requeue=False)
                return

            idempotency_key = (
                properties.headers.get("idempotency_key")
                if properties and properties.headers
                else None
            )
            # Intentar obtener el motivo del rechazo de las cabeceras
            motivo = (
                properties.headers.get("x-death", [{}])[0].get("reason", "desconocido")
                if properties and properties.headers
                else "desconocido"
            )

            try:
                ok = callback(mensaje, idempotency_key or "", motivo)
                if ok:
                    ch.basic_ack(delivery_tag=method.delivery_tag)
                else:
                    ch.basic_nack(delivery_tag=method.delivery_tag, requeue=True)
            except Exception as exc:  # noqa: BLE001
                logger.error("Error reprocesando mensaje DLQ: %s", exc)
                ch.basic_nack(delivery_tag=method.delivery_tag, requeue=True)

        canal.basic_consume(queue=dlq_cola, on_message_callback=_on_message)
        logger.info("Consumiendo DLQ %s (prefetch=%d)", dlq_cola, prefetch)
        canal.start_consuming()
    except KeyboardInterrupt:
        canal.stop_consuming()
    finally:
        conexion.close()


# Variables de contexto para trazado (importadas de tracing para usarlas aquí)
from conta_rizoma4.infra.tracing import (  # noqa: E402
    _padre_id_var,
    _span_id_var,
    _trace_id_var,
)
