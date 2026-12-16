# -*- coding: utf-8 -*-
"""
Bus de mensajes compartido — RabbitMQ.

Provee dos funciones:
    publicar_evento(cola, mensaje, idempotency_key)  -> publica a una cola
    consumir_eventos(cola, callback, prefetch=1)     -> consume una cola

Ambos servicios (conta-rizoma4 y rizoma4) usan este mismo módulo para
garantizar que el formato de los mensajes sea compatible.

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
    """
    conexion = _conexion()
    try:
        canal = conexion.channel()
        canal.queue_declare(queue=cola, durable=True)
        propiedades = pika.BasicProperties(
            delivery_mode=2,  # persistente
            headers={
                "idempotency_key": idempotency_key or "",
            },
        )
        canal.basic_publish(
            exchange="",
            routing_key=cola,
            body=json.dumps(mensaje, ensure_ascii=False),
            properties=propiedades,
        )
        logger.debug("Evento publicado en cola %s: %s", cola, idempotency_key)
    finally:
        conexion.close()


def consumir_eventos(
    cola: str,
    callback: Callable[[dict, str], bool],
    prefetch: int = 1,
) -> None:
    """Consume eventos de una cola de RabbitMQ.

    `callback(mensaje, idempotency_key)` debe devolver True si el mensaje
    se procesó correctamente (se hará ack), False si debe reencolarse.
    """
    conexion = _conexion()
    try:
        canal = conexion.channel()
        canal.queue_declare(queue=cola, durable=True)
        canal.basic_qos(prefetch_count=prefetch)

        def _on_message(ch, method, properties, body):
            try:
                mensaje = json.loads(body)
            except json.JSONDecodeError:
                logger.error("Mensaje no es JSON válido: %s", body[:200])
                ch.basic_nack(delivery_tag=method.delivery_tag, requeue=False)
                return

            idempotency_key = (
                properties.headers.get("idempotency_key")
                if properties and properties.headers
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

        canal.basic_consume(queue=cola, on_message_callback=_on_message)
        logger.info("Consumiendo cola %s (prefetch=%d)", cola, prefetch)
        canal.start_consuming()
    except KeyboardInterrupt:
        canal.stop_consuming()
    finally:
        conexion.close()
