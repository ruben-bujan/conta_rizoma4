#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Worker publicador de outbox — conta-rizoma4 -> rizoma4.

Lee eventos de la tabla outbox_asientos (PostgreSQL de cuenta) y los
publica al bus de mensajes RabbitMQ (cola: rizoma4.asientos).
Un consumidor en rizoma4 lee de esa cola y persiste los asientos.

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
    RABBITMQ_HOST, RABBITMQ_PORT, RABBITMQ_USER, RABBITMQ_PASS  (RabbitMQ)
    RIZOMA4_COLA                    (cola de destino, default: rizoma4.asientos)
"""

from __future__ import annotations

import argparse
import json
import logging
import os
import sys
import time
from datetime import datetime, timezone

import psycopg2
from psycopg2.extras import RealDictCursor

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from conta_rizoma4.config.postgresql import PG_URL
from conta_rizoma4.infra.bus_mensajes import publicar_evento
from conta_rizoma4.infra.prometheus_metrics import metricas, servidor_metricas

logger = logging.getLogger(__name__)

RIZOMA4_COLA = os.environ.get("RIZOMA4_COLA", "rizoma4.asientos")
MAX_INTENTOS = 10
BATCH_SIZE = 50

# --- Monitoreo ---
HEARTBEAT_PATH = os.environ.get(
    "WORKER_HEARTBEAT_PATH",
    "/tmp/worker_outbox_cuenta_heartbeat.txt",
)
_ultimo_heartbeat = 0.0


def escribir_heartbeat():
    """Escribe un archivo de timestamp para que un monitor externo pueda
    verificar que el worker está vivo."""
    try:
        valores = metricas.obtener_todos()
        with open(HEARTBEAT_PATH, "w", encoding="utf-8") as f:
            f.write(
                f"{datetime.now(timezone.utc).isoformat()}\n"
                f"publicados={valores.get('publicados', 0)}\n"
                f"errores={valores.get('errores', 0)}\n"
                f"lotes={valores.get('lotes', 0)}\n"
            )
    except OSError:
        pass  # No bloquear el worker por problemas de escritura de heartbeat


def log_metricas():
    """Loguea métricas actuales para sistemas de monitorizacion (Prometheus,
    etc. pueden parsear estos logs)."""
    valores = metricas.obtener_todos()
    logger.info(
        "METRICAS publicados=%d errores=%d lotes=%d",
        valores.get("publicados", 0),
        valores.get("errores", 0),
        valores.get("lotes", 0),
    )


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
    """Publica un evento en la cola RabbitMQ de rizoma4.

    Devuelve (exito, error). Si falla, el worker reintentará.
    """
    idempotency_key = evento.get("idempotency_key", "")
    try:
        publicar_evento(RIZOMA4_COLA, evento["payload"], idempotency_key)
        return True, None
    except Exception as exc:  # noqa: BLE001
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
    """Procesa un lote de eventos del outbox.

    Retorna (publicados, errores).
    """
    global _ultimo_heartbeat

    eventos = leer_eventos_no_procesados(conn)
    publicados = 0
    errores = 0

    if eventos:
        for evento in eventos:
            exito, error = publicar_en_rizoma4(evento)
            marcar_procesado(conn, evento["id"], exito, error)
            if exito:
                publicados += 1
                metricas.incrementar("publicados")
                logger.debug(
                    "Evento publicado a rizoma4: id=%s agregado=%s:%s tipo=%s",
                    evento["idempotency_key"], evento["agregado_tipo"], evento["agregado_id"],
                )
            else:
                errores += 1
                metricas.incrementar("errores")
                logger.warning(
                    "Error publicando evento %s (intento %d/%d): %s",
                    evento["idempotency_key"],
                    evento["intentos"] + 1,
                    MAX_INTENTOS,
                    error,
                )
        metricas.incrementar("lotes")

    # El latido refleja que el ciclo del worker sigue vivo aunque no haya
    # eventos pendientes en el outbox.
    ahora = time.time()
    if ahora - _ultimo_heartbeat > 30:
        escribir_heartbeat()
        log_metricas()
        _ultimo_heartbeat = ahora

    return publicados, errores


def bucle_continuo(intervalo: int = 5):
    """Ejecuta el worker en bucle continuo."""
    logger.info("Iniciando worker publicador de outbox (bucle continuo, intervalo=%ds)", intervalo)
    servidor_metricas.iniciar()
    escribir_heartbeat()
    while True:
        try:
            conn = obtener_conexion()
            try:
                publicados, errores = procesar_lote(conn)
                if publicados == 0 and errores == 0:
                    time.sleep(intervalo)
            finally:
                conn.close()
        except KeyboardInterrupt:
            logger.info("Worker detenido por el usuario")
            escribir_heartbeat()
            break
        except Exception as exc:  # noqa: BLE001
            logger.error("Error en bucle del worker: %s", exc)
            time.sleep(intervalo)


def una_pasada():
    """Ejecuta una pasada y sale."""
    logger.info("Ejecutando una pasada del worker publicador de outbox")
    servidor_metricas.iniciar()
    escribir_heartbeat()
    conn = obtener_conexion()
    try:
        publicados, errores = procesar_lote(conn)
        logger.info(
            "Eventos publicados en esta pasada: publicados=%d errores=%d",
            publicados,
            errores,
        )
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
