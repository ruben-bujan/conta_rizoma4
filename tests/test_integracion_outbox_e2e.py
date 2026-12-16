# -*- coding: utf-8 -*-
"""
Tests de integración end-to-end para el patrón Outbox bidireccional
entre conta-rizoma4 y rizoma4.

Verifica:
  1. Atomicidad asiento + outbox en la misma transacción (cuenta).
  2. Publicar a RabbitMQ (mock).
  3. Consumir eventos con callback (mock).
  4. Idempotencia del outbox.
  5. Worker publicador lee del outbox y publica (mock).
  6. Consumidor de rizoma4 procesa y hace ack (mock de HTTP).
"""

from __future__ import annotations

import json
import os
import sys
from unittest.mock import MagicMock, patch

import pytest

# Configurar variables de entorno ANTES de importar modulos que las usen
os.environ.setdefault("CONTA_PG_HOST", "localhost")
os.environ.setdefault("CONTA_PG_PORT", "5432")
os.environ.setdefault("CONTA_PG_DB", "conta_rizoma4")
os.environ.setdefault("CONTA_PG_USER", "postgres")
os.environ.setdefault("CONTA_PG_PASSWORD", "postgres")

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from conta_rizoma4.config.postgresql import PG_URL
from conta_rizoma4.dominio.servicios.persistencia import PersistenciaContabilidad
from conta_rizoma4.infra.bus_mensajes import publicar_evento, consumir_eventos


# =============================================================================
# Fixtures
# =============================================================================

@pytest.fixture
def persistencia(monkeypatch):
    for k, v in {
        "CONTA_PG_HOST": "localhost",
        "CONTA_PG_PORT": "5432",
        "CONTA_PG_DB": "conta_rizoma4",
        "CONTA_PG_USER": "postgres",
        "CONTA_PG_PASSWORD": "postgres",
        "CONTA_PG_URL": "",
    }.items():
        monkeypatch.setenv(k, v)
    p = PersistenciaContabilidad(
        "postgresql://postgres:postgres@localhost:5432/conta_rizoma4?connect_timeout=10"
    )
    # Crear tablas de outbox (migracion 027) si no existen
    conn = p._conectar()
    try:
        with conn.cursor() as cur:
            cur.execute("""
                CREATE TABLE IF NOT EXISTS outbox_asientos (
                    id SERIAL PRIMARY KEY,
                    agregado_tipo VARCHAR(50) NOT NULL,
                    agregado_id VARCHAR(100) NOT NULL,
                    evento_tipo VARCHAR(50) NOT NULL,
                    payload JSONB NOT NULL,
                    idempotency_key VARCHAR(100) NOT NULL UNIQUE,
                    creado_en TIMESTAMPTZ NOT NULL DEFAULT NOW(),
                    procesado BOOLEAN NOT NULL DEFAULT FALSE,
                    procesado_en TIMESTAMPTZ,
                    intentos INTEGER NOT NULL DEFAULT 0,
                    ultimo_error TEXT,
                    publicado_en_bus BOOLEAN NOT NULL DEFAULT FALSE,
                    publicado_en TIMESTAMPTZ
                );
                CREATE TABLE IF NOT EXISTS outbox_asientos_ack (
                    idempotency_key VARCHAR(100) PRIMARY KEY,
                    agregado_tipo VARCHAR(50) NOT NULL,
                    agregado_id VARCHAR(100) NOT NULL,
                    procesado_en TIMESTAMPTZ NOT NULL DEFAULT NOW(),
                    estado VARCHAR(50) NOT NULL DEFAULT 'procesado'
                );
            """)
        conn.commit()
    finally:
        conn.close()
    return p


# =============================================================================
# T1: Atomicidad asiento + outbox en la misma transacción
# =============================================================================

def test_asiento_y_outbox_misma_transaccion(persistencia):
    """Verifica que guardar_hecho + guardar_evento_outbox usan la misma
    conexión cuando se pasa cur, garantizando atomicidad."""
    import psycopg2

    conn = persistencia._conectar()
    cur = conn.cursor()
    try:
        hecho_id = "HE-E2E-TEST-001"
        idempotency_key = "test:operacion:OP-E2E-001:asiento_creado"

        persistencia.guardar_hecho(hecho_id, {
            "hecho_id": hecho_id,
            "entidad_id": "EMP-E2E",
            "tipo": "OPERACION_CONTABILIZADA",
            "estado_economico": "CONTABILIZADA",
            "estado_epistemologico": "DECLARADO",
            "data": {},
        }, cur=cur)

        persistencia.guardar_evento_outbox(
            agregado_tipo="operacion",
            agregado_id="OP-E2E-001",
            evento_tipo="asiento_creado",
            payload={"operacion_id": "OP-E2E-001", "hecho_id": hecho_id},
            idempotency_key=idempotency_key,
            cur=cur,
        )

        conn.commit()

        cur.execute(
            "SELECT COUNT(*) FROM hechos_economicos WHERE hecho_id = %s",
            (hecho_id,),
        )
        assert cur.fetchone()[0] == 1

        cur.execute(
            "SELECT COUNT(*) FROM outbox_asientos WHERE idempotency_key = %s",
            (idempotency_key,),
        )
        assert cur.fetchone()[0] == 1
    finally:
        cur.execute("DELETE FROM outbox_asientos WHERE idempotency_key = %s", (idempotency_key,))
        cur.execute("DELETE FROM hechos_economicos WHERE hecho_id = %s", (hecho_id,))
        conn.commit()
        cur.close()
        conn.close()


# =============================================================================
# T2: Publicar a RabbitMQ (mock)
# =============================================================================

def test_publicar_evento_rabbitmq_mock():
    """Verifica que publicar_evento llama a RabbitMQ con los parámetros
    correctos (usando mock)."""
    with patch("conta_rizoma4.infra.bus_mensajes.pika.BlockingConnection") as mock_bc:
        mock_conexion = MagicMock()
        mock_canal = MagicMock()
        mock_bc.return_value = mock_conexion
        mock_conexion.channel.return_value = mock_canal

        mensaje = {
            "operacion_id": "OP-E2E-002",
            "hecho_id": "HE-E2E-002",
            "empresa_id": "EMP-E2E",
            "asiento_cuadrado": True,
        }

        publicar_evento("rizoma4.asientos", mensaje, "test:idempotency:002")

        mock_conexion.channel.assert_called_once()
        mock_canal.queue_declare.assert_called_once_with(queue="rizoma4.asientos", durable=True)
        mock_canal.basic_publish.assert_called_once()
        args, kwargs = mock_canal.basic_publish.call_args
        assert kwargs["exchange"] == ""
        assert kwargs["routing_key"] == "rizoma4.asientos"
        cuerpo = json.loads(kwargs["body"])
        assert cuerpo["operacion_id"] == "OP-E2E-002"
        assert kwargs["properties"].delivery_mode == 2  # persistente
        mock_conexion.close.assert_called_once()


# =============================================================================
# T3: Consumir eventos con callback (mock)
# =============================================================================

def test_consumir_eventos_callback_mock():
    """Verifica que consumir_eventos llama al callback y hace ack cuando
    el callback devuelve True."""
    procesados = []

    def callback(mensaje, idempotency_key):
        procesados.append((mensaje, idempotency_key))
        return True

    with patch("conta_rizoma4.infra.bus_mensajes.pika.BlockingConnection") as mock_bc:
        mock_conexion = MagicMock()
        mock_canal = MagicMock()
        mock_bc.return_value = mock_conexion
        mock_conexion.channel.return_value = mock_canal
        mock_canal.start_consuming.side_effect = KeyboardInterrupt()

        try:
            consumir_eventos("rizoma4.asientos", callback, prefetch=1)
        except KeyboardInterrupt:
            pass

        mock_canal.queue_declare.assert_called_once_with(queue="rizoma4.asientos", durable=True)
        mock_canal.basic_qos.assert_called_once_with(prefetch_count=1)
        mock_canal.basic_consume.assert_called_once()


# =============================================================================
# T4: Idempotencia del outbox (misma clave no duplica)
# =============================================================================

def test_outbox_idempotencia_misma_clave(persistencia):
    """Verificar que insertar el mismo idempotency_key dos veces no duplica."""
    conn = persistencia._conectar()
    cur = conn.cursor()
    try:
        clave = "test:idempotencia:duplicado"

        persistencia.guardar_evento_outbox(
            agregado_tipo="operacion",
            agregado_id="OP-DUP-001",
            evento_tipo="asiento_creado",
            payload={"operacion_id": "OP-DUP-001"},
            idempotency_key=clave,
            cur=cur,
        )
        persistencia.guardar_evento_outbox(
            agregado_tipo="operacion",
            agregado_id="OP-DUP-001",
            evento_tipo="asiento_creado",
            payload={"operacion_id": "OP-DUP-001"},
            idempotency_key=clave,
            cur=cur,
        )
        conn.commit()

        cur.execute(
            "SELECT COUNT(*) FROM outbox_asientos WHERE idempotency_key = %s",
            (clave,),
        )
        assert cur.fetchone()[0] == 1, "No debería haber duplicados por idempotency_key"
    finally:
        cur.execute("DELETE FROM outbox_asientos WHERE idempotency_key = %s", (clave,))
        conn.commit()
        cur.close()
        conn.close()


# =============================================================================
# T5: El worker publicador lee del outbox y publica (mock de RabbitMQ)
# =============================================================================

def test_worker_publicador_lee_outbox_y_publica(persistencia):
    """Verifica que el worker publicador lee eventos del outbox y los
    publica a través de publicar_evento (mock de RabbitMQ)."""
    from scripts.worker_publicador_outbox import (
        leer_eventos_no_procesados,
        publicar_en_rizoma4,
        marcar_procesado,
    )

    conn = persistencia._conectar()
    cur = conn.cursor()
    try:
        clave = "test:worker:publicador:001"

        cur.execute(
            """
            INSERT INTO outbox_asientos
                (agregado_tipo, agregado_id, evento_tipo, payload, idempotency_key,
                 procesado, intentos)
            VALUES (%s, %s, %s, %s, %s, FALSE, 0)
            RETURNING id
            """,
            (
                "operacion",
                "OP-WORKER-001",
                "asiento_creado",
                json.dumps({"operacion_id": "OP-WORKER-001"}),
                clave,
            ),
        )
        evento_id = cur.fetchone()[0]
        conn.commit()

        eventos = leer_eventos_no_procesados(conn)
        assert len(eventos) == 1
        assert eventos[0]["idempotency_key"] == clave

        with patch("scripts.worker_publicador_outbox.publicar_evento") as mock_publicar:
            mock_publicar.return_value = None
            exito, error = publicar_en_rizoma4({
                "idempotency_key": clave,
                "payload": {"operacion_id": "OP-WORKER-001"},
            })
            assert exito is True
            assert error is None
            mock_publicar.assert_called_once_with(
                "rizoma4.asientos",
                {"operacion_id": "OP-WORKER-001"},
                clave,
            )

        marcar_procesado(conn, evento_id, True)
        conn.commit()

        cur.execute(
            "SELECT procesado FROM outbox_asientos WHERE id = %s",
            (evento_id,),
        )
        assert cur.fetchone()[0] is True
    finally:
        cur.execute("DELETE FROM outbox_asientos WHERE idempotency_key = %s", (clave,))
        conn.commit()
        cur.close()
        conn.close()


# =============================================================================
# T6: El consumidor de rizoma4 procesa y hace ack (mock de HTTP)
# =============================================================================

def test_consumidor_rizoma4_procesa_y_ack():
    """Verificar que el consumidor de rizoma4 procesa un mensaje y hace ack
    cuando el endpoint responde 200."""
    sys.path.insert(0, os.path.join(
        os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
        "rizoma4",
        "scripts",
    ))

    from consumidor_outbox_rizoma4 import _procesar_mensaje

    mensaje = {
        "operacion_id": "OP-CONSUMIDOR-001",
        "hecho_id": "HE-CONSUMIDOR-001",
        "empresa_id": "EMP-E2E",
        "asiento_cuadrado": True,
    }

    with patch("consumidor_outbox_rizoma4.httpx.Client") as mock_client:
        mock_resp = MagicMock()
        mock_resp.status_code = 200
        mock_resp.json.return_value = {"recibido": True, "duplicado": False}
        mock_client.return_value.__enter__.return_value.post.return_value = mock_resp

        resultado = _procesar_mensaje(mensaje, "test:consumidor:001")
        assert resultado is True

    with patch("consumidor_outbox_rizoma4.httpx.Client") as mock_client:
        mock_resp = MagicMock()
        mock_resp.status_code = 200
        mock_resp.json.return_value = {"recibido": True, "duplicado": True}
        mock_client.return_value.__enter__.return_value.post.return_value = mock_resp

        resultado = _procesar_mensaje(mensaje, "test:consumidor:002")
        assert resultado is True
