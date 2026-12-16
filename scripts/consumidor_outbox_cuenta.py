#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Consumidor de outbox — cuenta <- rizoma4.

Lee eventos de la cola RabbitMQ `cuenta.asientos` y los persiste en
conta-rizoma4 llamando al endpoint `POST /api-externo/operaciones` o
`POST /api-externo/certificados`.

Este consumidor implementa el lado cuenta del patrón Outbox bidireccional.

Soporte Dead Letter Queue (Extensión 2):
  - Los mensajes que fallan repetidamente se envían a la cola DLQ
    `<cola>.dlq` para inspección y reprocesamiento manual.

Uso:
    python scripts/consumidor_outbox_cuenta.py

Variables de entorno:
    RABBITMQ_HOST, RABBITMQ_PORT, RABBITMQ_USER, RABBITMQ_PASS  (RabbitMQ)
    CONTA_RIZOMA4_URL              (URL de la API de cuenta, default http://localhost:8000)
    CONTA_JWT_TOKEN                (token JWT opcional para auth en cuenta)
    CUENTA_COLA                    (cola de origen, default: cuenta.asientos)
    USAR_DLQ                       (1 para habilitar DLQ, 0 para deshabilitar)
"""

from __future__ import annotations

import json
import logging
import os
import sys
import time

import httpx

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from conta_rizoma4.infra.bus_mensajes import (
    configurar_dlx_y_dlq,
    consumir_dlq,
    consumir_eventos,
)
from conta_rizoma4.infra.schema_registry import schema_registry

logger = logging.getLogger(__name__)

RABBITMQ_HOST = os.environ.get("RABBITMQ_HOST", "localhost")
RABBITMQ_PORT = int(os.environ.get("RABBITMQ_PORT", "5672"))
RABBITMQ_USER = os.environ.get("RABBITMQ_USER", "guest")
RABBITMQ_PASS = os.environ.get("RABBITMQ_PASS", "guest")
CONTA_RIZOMA4_URL = os.environ.get("CONTA_RIZOMA4_URL", "http://localhost:8000")
CONTA_JWT_TOKEN = os.environ.get("CONTA_JWT_TOKEN", "")
CUENTA_COLA = os.environ.get("CUENTA_COLA", "cuenta.asientos")
USAR_DLQ = os.environ.get("USAR_DLQ", "1") == "1"

MAX_INTENTOS = 10


def _procesar_mensaje(mensaje: dict, idempotency_key: str) -> bool:
    """Procesa un mensaje de la cola: lo envía al endpoint de cuenta.

    Devuelve True si se procesó correctamente (se hará ack).
    """
    try:
        # Validar esquema antes de procesar (Extensión 3)
        valido, error = schema_registry.validar(mensaje, "asiento_creado")
        if not valido:
            logger.error(
                "Mensaje no cumple esquema asiento_creado: %s (clave=%s)",
                error, idempotency_key,
            )
            return False
        # Migrar si es necesario
        mensaje = schema_registry.migrar(mensaje, "asiento_creado")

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


def _procesar_dlq(mensaje: dict, idempotency_key: str, motivo: str) -> bool:
    """Procesa un mensaje de la DLQ.

    Intenta reprocesar el mensaje. Si falla de nuevo, se deja en la DLQ
    para inspección manual.
    """
    logger.warning(
        "Reprocesando mensaje DLQ: clave=%s motivo=%s operacion=%s",
        idempotency_key, motivo, mensaje.get("operacion_id", "desconocido"),
    )
    return _procesar_mensaje(mensaje, idempotency_key)


def main():
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s %(levelname)s %(name)s: %(message)s",
    )

    logger.info(
        "Iniciando consumidor outbox cuenta (cola: %s, dlq: %s)",
        CUENTA_COLA, USAR_DLQ,
    )

    # Configurar DLQ si está habilitada
    if USAR_DLQ:
        dlq_cola = configurar_dlx_y_dlq(CUENTA_COLA)
        logger.info("Cola DLQ: %s", dlq_cola)

    consumir_eventos(
        cola=CUENTA_COLA,
        callback=_procesar_mensaje,
        prefetch=1,
        usar_dlq=USAR_DLQ,
    )


if __name__ == "__main__":
    main()
