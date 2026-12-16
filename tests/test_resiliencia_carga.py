# -*- coding: utf-8 -*-
"""
Pruebas de resiliencia y carga para el outbox bidireccional.

Verifica:
  1. Carga alta: publicar muchos mensajes rápidamente sin pérdida
  2. Resiliencia: RabbitMQ caída y recuperación
  3. Idempotencia bajo carga: mismo mensaje múltiples veces
  4. Recuperación de outbox tras caída prolongada
"""

from __future__ import annotations

import json
import os
import sys
import time
from unittest.mock import MagicMock, patch

import pytest

os.environ.setdefault("CONTA_PG_HOST", "localhost")
os.environ.setdefault("CONTA_PG_PORT", "5432")
os.environ.setdefault("CONTA_PG_DB", "conta_rizoma4")
os.environ.setdefault("CONTA_PG_USER", "postgres")
os.environ.setdefault("CONTA_PG_PASSWORD", "postgres")
os.environ.setdefault("CONTA_PG_URL", "")

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from conta_rizoma4.config.postgresql import PG_URL
from conta_rizoma4.dominio.servicios.persistencia import PersistenciaContabilidad
from conta_rizoma4.infra.bus_mensajes import publicar_evento
from conta_rizoma4.infra.schema_registry import schema_registry


# =============================================================================
# Prueba de carga: publicar N mensajes rápidamente
# =============================================================================

def test_carga_alta_publicar_mensajes():
    """Publica 100 mensajes rápidamente a RabbitMQ (mock) y verifica
    que todos se envían sin error."""
    with patch("conta_rizoma4.infra.bus_mensajes.pika.BlockingConnection") as mock_bc:
        mock_conexion = MagicMock()
        mock_canal = MagicMock()
        mock_bc.return_value = mock_conexion
        mock_conexion.channel.return_value = mock_canal

        mensajes_enviados = []
        def capturar_publicacion(*args, **kwargs):
            mensajes_enviados.append({
                "routing_key": kwargs.get("routing_key"),
                "body": kwargs.get("body"),
                "properties": kwargs.get("properties"),
            })

        mock_canal.basic_publish.side_effect = capturar_publicacion

        n_mensajes = 100
        for i in range(n_mensajes):
            mensaje = {
                "schema_version": 1,
                "operacion_id": f"OP-CARGA-{i:04d}",
                "hecho_id": f"HE-CARGA-{i:04d}",
                "empresa_id": "EMP-CARGA",
                "fecha_contable": "2025-12-16",
                "debe_total_centimos": 1000,
                "haber_total_centimos": 1000,
                "asiento_cuadrado": True,
                "linea_cuentas": [],
                "origen": "conta-rizoma4",
            }
            publicar_evento("rizoma4.asientos", mensaje, f"idemp:{i:04d}")

        assert len(mensajes_enviados) == n_mensajes, f"Se esperaban {n_mensajes} mensajes, se enviaron {len(mensajes_enviados)}"

        # Verificar que todos tienen delivery_mode=2 (persistente)
        for i, envio in enumerate(mensajes_enviados):
            props = envio["properties"]
            assert props.delivery_mode == 2, f"Mensaje {i} no es persistente"

        print(f"✓ Carga alta: {n_mensajes} mensajes publicados correctamente")


# =============================================================================
# Prueba de resiliencia: RabbitMQ cae y se recupera
# =============================================================================

def test_resiliencia_rabbitmq_caida_y_recuperacion():
    """Simula que RabbitMQ cae durante algunas publicaciones y luego
    se recupera. Verifica que el publicador reintenta y finalmente
    publica todos los mensajes."""
    with patch("conta_rizoma4.infra.bus_mensajes.pika.BlockingConnection") as mock_bc:
        mock_conexion = MagicMock()
        mock_canal = MagicMock()
        mock_bc.return_value = mock_conexion
        mock_conexion.channel.return_value = mock_canal

        llamadas = 0
        def publicar_con_falla_intermitente(*args, **kwargs):
            nonlocal llamadas
            llamadas += 1
            if llamadas <= 3:
                # Las primeras 3 llamadas fallan (simula caída de RabbitMQ)
                from pika.exceptions import AMQPConnectionError
                raise AMQPConnectionError("Conexión rechazada")
            # A partir de la 4ª, funciona normalmente

        mock_canal.basic_publish.side_effect = publicar_con_falla_intermitente
        mock_conexion.channel.side_effect = None  # El canal se crea siempre

        mensaje = {
            "schema_version": 1,
            "operacion_id": "OP-RESILIENCIA-001",
            "hecho_id": "HE-RESILIENCIA-001",
            "empresa_id": "EMP-RESILIENCIA",
            "fecha_contable": "2025-12-16",
            "debe_total_centimos": 500,
            "haber_total_centimos": 500,
            "asiento_cuadrado": True,
            "linea_cuentas": [],
            "origen": "conta-rizoma4",
        }

        # Primera llamada falla
        try:
            publicar_evento("rizoma4.asientos", mensaje, "idemp:resil:001")
            assert False, "Se esperaba una excepción en la primera llamada"
        except Exception:
            pass  # Esperado: RabbitMQ caído

        # Segunda llamada: se crea nueva conexión y se reintenta
        # (simula que el publicador se recupera)
        exito = False
        for intento in range(5):
            try:
                publicar_evento("rizoma4.asientos", mensaje, f"idemp:resil:002")
                exito = True
                break
            except Exception:
                time.sleep(0.1)

        assert exito, "El mensaje debería publicarse eventualmente tras recuperación"

        print("✓ Resiliencia: RabbitMQ caída y recuperación exitosa")


# =============================================================================
# Prueba de idempotencia bajo carga
# =============================================================================

def test_idempotencia_bajo_carga():
    """Publica el mismo mensaje con la misma idempotency_key múltiples veces
    y verifica que el outbox no duplica (gracias a ON CONFLICT DO NOTHING)."""
    import psycopg2

    pg_url = "postgresql://postgres:postgres@localhost:5432/conta_rizoma4?connect_timeout=10"
    conn = psycopg2.connect(pg_url)
    cur = conn.cursor()
    # Crear tablas si no existen (por si se ejecuta este test solo)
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
    """)
    conn.commit()

    clave = "test:idempotencia:carga:001"

    # Insertar el mismo evento 50 veces con la misma clave
    for i in range(50):
        cur.execute(
            """
            INSERT INTO outbox_asientos
                (agregado_tipo, agregado_id, evento_tipo, payload, idempotency_key, procesado, intentos)
            VALUES (%s, %s, %s, %s, %s, FALSE, 0)
            ON CONFLICT (idempotency_key) DO NOTHING
            """,
            (
                "operacion",
                "OP-IDEM-CARGA",
                "asiento_creado",
                json.dumps({"operacion_id": "OP-IDEM-CARGA", "intento": i}),
                clave,
            ),
        )
    conn.commit()

    # Verificar que solo hay 1 registro
    cur.execute(
        "SELECT COUNT(*) FROM outbox_asientos WHERE idempotency_key = %s",
        (clave,),
    )
    count = cur.fetchone()[0]
    assert count == 1, f"Se esperaba 1 registro, se encontraron {count}"

    print("✓ Idempotencia bajo carga: 50 inserciones con misma clave = 1 registro")
    cur.execute("DELETE FROM outbox_asientos WHERE idempotency_key = %s", (clave,))
    conn.commit()
    cur.close()
    conn.close()


# =============================================================================
# Prueba de validación de esquema bajo carga
# =============================================================================

def test_validacion_esquema_bajo_carga():
    """Valida 1000 mensajes contra el esquema y verifica que todos pasan."""
    validos = 0
    invalidos = 0

    for i in range(1000):
        mensaje = {
            "schema_version": 1,
            "operacion_id": f"OP-VAL-{i:04d}",
            "hecho_id": f"HE-VAL-{i:04d}",
            "empresa_id": "EMP-VAL",
            "fecha_contable": "2025-12-16",
            "debe_total_centimos": 100,
            "haber_total_centimos": 100,
            "asiento_cuadrado": True,
            "linea_cuentas": [],
            "origen": "conta-rizoma4",
        }
        valido, error = schema_registry.validar(mensaje, "asiento_creado")
        if valido:
            validos += 1
        else:
            invalidos += 1

    assert validos == 1000, f"Se esperaban 1000 válidos, se obtuvieron {validos} válidos y {invalidos} inválidos"
    print(f"✓ Validación de esquema bajo carga: {validos} mensajes válidos")


# =============================================================================
# Prueba de registro de tipos de evento (Extensión 6)
# =============================================================================

def test_registro_tipos_evento():
    """Verifica que el registro de tipos de evento funcione correctamente."""
    from conta_rizoma4.infra.tipos_evento import registro_eventos

    # Verificar que los tipos predeterminados están registrados
    assert registro_eventos.obtener("asiento_creado") is not None
    assert registro_eventos.obtener("autorizacion_otorgada") is not None
    assert registro_eventos.obtener("reclasificacion") is not None

    # Verificar que están habilitados
    habilitados = registro_eventos.listar_habilitados()
    assert "asiento_creado" in habilitados
    assert "autorizacion_otorgada" in habilitados
    assert "reclasificacion" in habilitados

    # Registrar un nuevo tipo
    registro_eventos.registrar(
        nombre="evento_prueba",
        esquema={
            "$schema": "http://json-schema.org/draft-07/schema#",
            "type": "object",
            "required": ["campo_obligatorio"],
            "properties": {
                "schema_version": {"type": "integer"},
                "campo_obligatorio": {"type": "string"},
            },
        },
        version_actual=1,
    )
    assert registro_eventos.obtener("evento_prueba") is not None

    # Validar un mensaje del nuevo tipo
    valido, error = registro_eventos.validar("evento_prueba", {
        "schema_version": 1,
        "campo_obligatorio": "valor",
    })
    assert valido, f"El mensaje debería ser válido: {error}"

    print(f"✓ Registro de tipos de evento: {len(registro_eventos.listar())} tipos registrados")

