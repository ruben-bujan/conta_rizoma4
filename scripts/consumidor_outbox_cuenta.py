#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Consumidor de outbox — cuenta <- rizoma4.

Lee eventos de la cola RabbitMQ `cuenta.asientos` y los persiste en
conta-rizoma4 llamando al endpoint `POST /api-externo/operaciones` o
`POST /api-externo/certificados`.

Este consumidor implementa el lado cuenta del patrón Outbox bidireccional.

Uso:
    python scripts/consumidor_outbox_cuenta.py

Variables de entorno:
    RABBITMQ_HOST, RABBITMQ_PORT, RABBITMQ_USER, RABBITMQ_PASS  (RabbitMQ)
    CONTA_RIZOMA4_URL              (URL de la API de cuenta, default http://localhost:8000)
    CONTA_JWT_TOKEN                (token JWT opcional para auth en cuenta)
    CUENTA_COLA                    (cola de origen, default: cuenta.asientos)
"""

from __future__ import annotations

import json
import logging
import os
import sys
import time

import httpx
import pika

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

logger = logging.getLogger(__name__)

RABBITMQ_HOST = os.environ.get("RABBITMQ_HOST", "localhost")
RABBITMQ_PORT = int(os.environ.get("RABBITMQ_PORT", "5672"))
RABBITMQ_USER = os.environ.get("RABBITMQ_USER", "guest")
RABBITMQ_PASS = os.environ.get("RABBITMQ_PASS", "guest")
CONTA_RIZOMA4_URL = os.environ.get("CONTA_RIZOMA4_URL", "http://localhost:8000")
CONTA_JWT_TOKEN = os.environ.get("CONTA_JWT_TOKEN", "")
CUENTA_COLA = os.environ.get("CUENTA_COLA", "cuenta.asientos")

MAX_INTENTOS = 10


def _conexion_rabbitmq():
    credenciales = pika.PlainCredentials(RABBITMQ_USER, RABBITMQ_PASS)
    parametros = pika.ConnectionParameters(
        host=RABBITMQ_HOST,
        port=RABBITMQ_PORT,
        credentials=credenciales,
        heartbeat=60,
        blocked_connection_timeout=300,
    )
    return pika.BlockingConnection(parametros)


def _procesar_mensaje(mensaje: dict, idempotency_key: str) -> bool:
    """Procesa un mensaje de la cola: lo envía al endpoint de cuenta.

    Devuelve True si se procesó correctamente (se hará ack).
    """
    try:
        headers = {"Content-Type": "application/json"}
        if CONTA_JWT_TOKEN:
            headers["Authorization"] = f"Bearer {CONTA_JWT_TOKEN}"
        if idempotency_key:
            headers["Idempotency-Key"] = idempotency_key

        # Elegir endpoint según el tipo de agregado
        agregado_tipo = mensaje.get("agregado_tipo") or "operacion"
        if agregado_tipo == "certificado":
            endpoint = "/api-externo/certificados"
        else:
            endpoint = "/api-externo/operaciones"

        with httpx.Client(timeout=15.0) as client:
            resp = client.post(
                f"{CONTA_RIZOMA4_URL}{endpoint}",
                json=mensaje,
                headers=headers,
            )
            if resp.status_code in (200, 201):
                logger.info("Asiento persistido en cuenta: %s", mensaje.get("operacion_id"))
                return True
            else:
                logger.error(
                    "Error persistiendo en cuenta: HTTP %s: %s",
                    resp.status_code, resp.text[:200],
                )
                return False
    except Exception as exc:  # noqa: BLE001
        logger.error("Excepción procesando mensaje: %s", exc)
        return False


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
        ok = _procesar_mensaje(mensaje, idempotency_key or "")
        if ok:
            ch.basic_ack(delivery_tag=method.delivery_tag)
        else:
            ch.basic_nack(delivery_tag=method.delivery_tag, requeue=True)
    except Exception as exc:  # noqa: BLE001
        logger.error("Error en callback: %s", exc)
        ch.basic_nack(delivery_tag=method.delivery_tag, requeue=True)


def main():
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s %(levelname)s %(name)s: %(message)s",
    )

    logger.info("Iniciando consumidor outbox cuenta (cola: %s)", CUENTA_COLA)

    while True:
        try:
            conexion = _conexion_rabbitmq()
            try:
                canal = conexion.channel()
                canal.queue_declare(queue=CUENTA_COLA, durable=True)
                canal.basic_qos(prefetch_count=1)
                canal.basic_consume(
                    queue=CUENTA_COLA,
                    on_message_callback=_on_message,
                )
                logger.info("Consumiendo cola %s...", CUENTA_COLA)
                canal.start_consuming()
            except KeyboardInterrupt:
                canal.stop_consuming()
                break
            finally:
                conexion.close()
        except pika.exceptions.AMQPConnectionError as exc:
            logger.error("No se pudo conectar a RabbitMQ: %s. Reintentando en 5s...", exc)
            time.sleep(5)
        except KeyboardInterrupt:
            break


if __name__ == "__main__":
    main()
