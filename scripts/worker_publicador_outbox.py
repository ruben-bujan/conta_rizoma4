#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Worker publicador de outbox — conta-rizoma4 -> rizoma4.

Lee eventos de la tabla outbox_asientos (PostgreSQL de cuenta) y los
reenvía a rizoma4 vía HTTP (POST /contabilidad/asiento).

Este worker implementa el patrón Outbox: los eventos se escriben en la
misma transacción que el asiento contable, y este worker se encarga de
publicarlos de forma confiable con reintentos.

Uso:
    python scripts/worker_publicador_outbox.py --loop          # bucle continuo
    python scripts/worker_publicador_outbox.py --once          # una pasada y salir
    python scripts/worker_publicador_outbox.py --loop --interval 5  # bucle cada 5s

Variables de entorno:
    CONTA_PG_URL, CONTA_PG_HOST, CONTA_PG_PORT, CONTA_PG_DB,
    CONTA_PG_USER, CONTA_PG_PASSWORD  (conexión PostgreSQL de cuenta)
    RIZOMA4_URL                      (URL base de la API de rizoma4, default http://localhost:8001)
    RIZOMA4_TOKEN                    (token JWT opcional para auth en rizoma4)
"""

from __future__ import annotations

import argparse
import json
import logging
import os
import sys
import time
import uuid
from datetime import datetime, timezone

import httpx
import psycopg2
from psycopg2.extras import RealDictCursor

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from conta_rizoma4.config.postgresql import PG_URL

logger = logging.getLogger(__name__)

RIZOMA4_URL = os.environ.get("RIZOMA4_URL", "http://localhost:8001")
RIZOMA4_TOKEN = os.environ.get("RIZOMA4_TOKEN", "")
MAX_INTENTOS = 10
BATCH_SIZE = 50


def obtener_conexion():
    return psycopg2.connect(PG_URL)


def leer_eventos_no_procesados(conn, limite: int = BATCH_SIZE):
    """Lee eventos del outbox no procesados y con intentos < MAX_INTENTOS."""
    with conn.cursor(cursor_factory=RealDictCursor) as cur:
        cur.execute(
            """
            SELECT id, agregado_tipo, agregado_id, evento_tipo, payload,
                   idempotency_key, intentos, ultimo_error, creado_en
            FROM outbox_asientos
            WHERE NOT procesado
              AND intentos < %s
            ORDER BY creado_en ASC
            LIMIT %s
            FOR UPDATE SKIP LOCKED
            """,
            (MAX_INTENTOS, limite),
        )
        return cur.fetchall()


def publicar_en_rizoma4(evento: dict) -> tuple[bool, str | None]:
    """Envía un evento a rizoma4 vía HTTP. Devuelve (exito, error)."""
    payload = evento["payload"]
    headers = {"Content-Type": "application/json"}
    if RIZOMA4_TOKEN:
        headers["Authorization"] = f"Bearer {RIZOMA4_TOKEN}"
    # Cabecera de idempotencia para evitar duplicados en rizoma4
    headers["Idempotency-Key"] = evento["idempotency_key"]

    try:
        with httpx.Client(timeout=15.0) as client:
            resp = client.post(
                f"{RIZOMA4_URL}/contabilidad/asiento",
                json=payload,
                headers=headers,
            )
            if resp.status_code in (200, 201):
                return True, None
            else:
                return False, f"HTTP {resp.status_code}: {resp.text[:200]}"
    except httpx.RequestError as exc:
        return False, str(exc)


def marcar_procesado(conn, evento_id: int, exito: bool, error: str | None = None):
    """Marca un evento como procesado en el outbox."""
    with conn.cursor() as cur:
        if exito:
            cur.execute(
                """
                UPDATE outbox_asientos
                SET procesado = TRUE,
                    procesado_en = NOW(),
                    publicado_en_bus = TRUE,
                    publicado_en = NOW()
                WHERE id = %s
                """,
                (evento_id,),
            )
        else:
            cur.execute(
                """
                UPDATE outbox_asientos
                SET intentos = intentos + 1,
                    ultimo_error = %s
                WHERE id = %s
                """,
                (error, evento_id),
            )
        conn.commit()


def procesar_lote(conn):
    """Procesa un lote de eventos del outbox."""
    eventos = leer_eventos_no_procesados(conn)
    if not eventos:
        return 0

    publicados = 0
    for evento in eventos:
        exito, error = publicar_en_rizoma4(evento)
        marcar_procesado(conn, evento["id"], exito, error)
        if exito:
            publicados += 1
            logger.info(
                "Evento publicado a rizoma4: id=%s agregado=%s:%s tipo=%s",
                evento["idempotency_key"],
                evento["agregado_tipo"],
                evento["agregado_id"],
            )
        else:
            logger.warning(
                "Error publicando evento %s (intento %d/%d): %s",
                evento["idempotency_key"],
                evento["intentos"] + 1,
                MAX_INTENTOS,
                error,
            )

    return publicados


def bucle_continuo(intervalo: int = 5):
    """Ejecuta el worker en bucle continuo."""
    logger.info("Iniciando worker publicador de outbox (bucle continuo, intervalo=%ds)", intervalo)
    while True:
        try:
            conn = obtener_conexion()
            try:
                n = procesar_lote(conn)
                if n == 0:
                    time.sleep(intervalo)
            finally:
                conn.close()
        except KeyboardInterrupt:
            logger.info("Worker detenido por el usuario")
            break
        except Exception as exc:  # noqa: BLE001
            logger.error("Error en bucle del worker: %s", exc)
            time.sleep(intervalo)


def una_pasada():
    """Ejecuta una pasada y sale."""
    logger.info("Ejecutando una pasada del worker publicador de outbox")
    conn = obtener_conexion()
    try:
        n = procesar_lote(conn)
        logger.info("Eventos publicados en esta pasada: %d", n)
    finally:
        conn.close()


def main():
    parser = argparse.ArgumentParser(description="Worker publicador de outbox cuenta->rizoma4")
    parser.add_argument("--loop", action="store_true", help="Ejecutar en bucle continuo")
    parser.add_argument("--interval", type=int, default=5, help="Intervalo entre pasadas (segundos)")
    parser.add_argument("--once", action="store_true", help="Una pasada y salir")
    parser.add_argument("--verbose", action="store_true", help="Logging detallado")
    args = parser.parse_args()

    nivel = logging.DEBUG if args.verbose else logging.INFO
    logging.basicConfig(
        level=nivel,
        format="%(asctime)s %(levelname)s %(name)s: %(message)s",
    )

    if args.loop:
        bucle_continuo(args.interval)
    else:
        una_pasada()


if __name__ == "__main__":
    main()
