#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Job de reconciliación — conta-rizoma4.

Busca asientos en la tabla hechos_economicos que NO tienen entrada
correspondiente en outbox_asientos y los inserta al outbox para que el
worker publicador los reenvíe a rizoma4.

Esto cubre el caso de asientos creados por otros medios (SQL directo,
otros endpoints, scripts) que no pasaron por el flujo normal de
api_externo.py.

Uso:
    python scripts/reconciliar_outbox.py --once     # una pasada y salir
    python scripts/reconciliar_outbox.py --loop     # bucle continuo
"""

from __future__ import annotations

import argparse
import hashlib
import json
import logging
import os
import sys
import time
from datetime import datetime, timezone

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from conta_rizoma4.config.postgresql import PG_URL

logger = logging.getLogger(__name__)

BATCH_SIZE = 100


def obtener_conexion():
    import psycopg2
    return psycopg2.connect(PG_URL)


def encontrar_asientos_sin_outbox(conn, limite: int = BATCH_SIZE):
    """Busca hechos_economicos sin entrada en outbox_asientos."""
    from conta_rizoma4.dominio.servicios.persistencia import _dumps

    with conn.cursor() as cur:
        cur.execute(
            """
            SELECT h.hecho_id, h.entidad_id, h.tipo, h.estado_economico,
                   h.estado_epistemologico, h.data, h.fecha_registro
            FROM hechos_economicos h
            WHERE h.tipo IN ('OPERACION_CONTABILIZADA', 'CERTIFICACION')
              AND NOT EXISTS (
                  SELECT 1 FROM outbox_asientos o
                  WHERE o.agregado_id = h.hecho_id
                    AND o.evento_tipo = 'asiento_creado'
              )
            ORDER BY h.fecha_registro ASC
            LIMIT %s
            FOR UPDATE SKIP LOCKED
            """,
            (limite,),
        )
        return cur.fetchall()


def insertar_en_outbox(conn, hecho_id, entidad_id, tipo, estado_economico,
                       estado_epistemologico, data, fecha_registro):
    """Inserta un evento al outbox para un asiento existente."""
    from conta_rizoma4.dominio.servicios.persistencia import _dumps

    if isinstance(data, str):
        try:
            data = json.loads(data)
        except (json.JSONDecodeError, TypeError):
            data = {}
    elif not isinstance(data, dict):
        data = {}

    relaciones = data.get("relaciones", {}) if isinstance(data, dict) else {}
    operacion_id = (
        relaciones.get("operacion_id")
        or hecho_id.replace("HE-OP-", "")
        or hecho_id.replace("HE-CERT-", "")
    )
    hecho_rel_id = (
        relaciones.get("hecho_id")
        or hecho_id
    )
    empresa_id = data.get("entidad_id") or entidad_id

    lineas = data.get("lineas", [])
    if isinstance(lineas, str):
        try:
            lineas = json.loads(lineas)
        except (json.JSONDecodeError, TypeError):
            lineas = []

    debe_total = sum(l.get("debe_centimos", 0) for l in lineas)
    haber_total = sum(l.get("haber_centimos", 0) for l in lineas)
    asiento_cuadrado = debe_total == haber_total

    idempotency_key = f"{tipo}:{operacion_id}:asiento_creado:{hashlib.sha256(hecho_id.encode()).hexdigest()[:12]}"

    payload = {
        "operacion_id": operacion_id,
        "hecho_id": hecho_rel_id,
        "empresa_id": empresa_id,
        "fecha_contable": (
            data.get("fecha_contable")
            or (fecha_registro.isoformat() if fecha_registro else None)
        ),
        "debe_total_centimos": debe_total,
        "haber_total_centimos": haber_total,
        "asiento_cuadrado": asiento_cuadrado,
        "linea_cuentas": [l.get("cuenta", "") for l in lineas],
        "subdominio_iae": (
            relaciones.get("subdominio_iae_codigo")
            or relaciones.get("subdominio_iae")
        ),
        "tipo_operacion": relaciones.get("tipo_operacion"),
        "origen": "conta-rizoma4",
        "reconciliado": True,
    }

    with conn.cursor() as cur:
        cur.execute(
            """
            INSERT INTO outbox_asientos
                (agregado_tipo, agregado_id, evento_tipo, payload,
                 idempotency_key)
            VALUES (%s, %s, %s, %s, %s)
            ON CONFLICT (idempotency_key) DO NOTHING
            """,
            (
                tipo,
                operacion_id,
                "asiento_creado",
                _dumps(payload),
                idempotency_key,
            ),
        )
        conn.commit()


def ejecutar_reconciliacion(conn):
    """Ejecuta una pasada de reconciliación."""
    asientos = encontrar_asientos_sin_outbox(conn)
    if not asientos:
        logger.info("No hay asientos sin outbox para reconciliar")
        return 0

    insertados = 0
    for asiento in asientos:
        (
            hecho_id, entidad_id, tipo, estado_economico,
            estado_epistemologico, data, fecha_registro,
        ) = asiento
        try:
            insertar_en_outbox(
                conn, hecho_id, entidad_id, tipo, estado_economico,
                estado_epistemologico, data, fecha_registro,
            )
            insertados += 1
            logger.info(
                "Reconciliado asiento %s en outbox (operacion=%s)",
                hecho_id, operacion_id if 'operacion_id' in dir() else hecho_id,
            )
        except Exception as exc:  # noqa: BLE001
            logger.error(
                "Error reconciliando asiento %s: %s", hecho_id, exc
            )

    return insertados


def bucle_continuo(intervalo: int = 60):
    """Ejecuta el job en bucle continuo."""
    logger.info("Iniciando job de reconciliación outbox (intervalo=%ds)", intervalo)
    while True:
        try:
            conn = obtener_conexion()
            try:
                n = ejecutar_reconciliacion(conn)
                if n == 0:
                    time.sleep(intervalo)
            finally:
                conn.close()
        except KeyboardInterrupt:
            logger.info("Job detenido por el usuario")
            break
        except Exception as exc:  # noqa: BLE001
            logger.error("Error en bucle de reconciliación: %s", exc)
            time.sleep(intervalo)


def una_pasada():
    """Ejecuta una pasada y sale."""
    logger.info("Ejecutando una pasada de reconciliación outbox")
    conn = obtener_conexion()
    try:
        n = ejecutar_reconciliacion(conn)
        logger.info("Asientos reconciliados en esta pasada: %d", n)
    finally:
        conn.close()


def main():
    parser = argparse.ArgumentParser(description="Job de reconciliación outbox conta-rizoma4")
    parser.add_argument("--loop", action="store_true", help="Ejecutar en bucle continuo")
    parser.add_argument("--interval", type=int, default=60, help="Intervalo entre pasadas (segundos)")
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
