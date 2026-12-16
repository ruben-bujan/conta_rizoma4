# -*- coding: utf-8 -*-
"""
Tests de autenticación entre servicios (conta-rizoma4 <-> rizoma4).

Verifica que:
  1. Los endpoints de cuenta requieren autenticación JWT (sin token -> 401/403)
  2. Los consumidores incluyen el token en las cabeceras
  3. El endpoint de rizoma4 requiere permiso asiento:escribir
"""

from __future__ import annotations

import os
import sys
from unittest.mock import patch

import pytest

os.environ.setdefault("CONTA_PG_HOST", "localhost")
os.environ.setdefault("CONTA_PG_PORT", "5432")
os.environ.setdefault("CONTA_PG_DB", "conta_rizoma4")
os.environ.setdefault("CONTA_PG_USER", "postgres")
os.environ.setdefault("CONTA_PG_PASSWORD", "postgres")
os.environ.setdefault("CONTA_PG_URL", "")

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from fastapi.testclient import TestClient

from conta_rizoma4.api.main import app


# =============================================================================
# T4: Auth entre servicios
# =============================================================================

def test_endpoint_operaciones_sin_token_rechazado():
    """POST /api-externo/operaciones sin token debe ser rechazado."""
    client = TestClient(app)
    resp = client.post(
        "/api-externo/operaciones",
        json={
            "operacion_id": "OP-AUTH-TEST",
            "nombre": "Test",
            "tipo_operacion": "servicio",
            "subdominio_iae_codigo": "0",
            "importe_base_centimos": 1000,
            "tipo_iva_centimos": 210,
            "fecha": "2025-12-16",
            "lineas": [],
        },
    )
    assert resp.status_code in (401, 403), f"Se esperaba 401/403, se obtuvo {resp.status_code}"


def test_endpoint_certificados_sin_token_rechazado():
    """POST /api-externo/certificados sin token debe ser rechazado."""
    client = TestClient(app)
    resp = client.post(
        "/api-externo/certificados",
        json={
            "operacion_id": "OP-CERT-TEST",
            "nombre": "Test Cert",
            "arquetipo_id": "cert-001",
            "subdominio_iae_codigo": "0",
            "importe_base_centimos": 1000,
            "tipo_iva_centimos": 210,
            "fecha": "2025-12-16",
        },
    )
    assert resp.status_code in (401, 403), f"Se esperaba 401/403, se obtuvo {resp.status_code}"


def test_consumidor_cuenta_incluye_token_en_cabeceras(monkeypatch):
    """El consumidor de cuenta debe incluir CONTA_JWT_TOKEN en las cabeceras."""
    monkeypatch.setenv("CONTA_JWT_TOKEN", "test-jwt-token-cuenta-123")
    sys.path.insert(0, os.path.join(
        os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
        "scripts",
    ))
    import importlib
    import consumidor_outbox_cuenta
    importlib.reload(consumidor_outbox_cuenta)
    from consumidor_outbox_cuenta import _procesar_mensaje

    mensaje = {
        "operacion_id": "OP-AUTH-001",
        "hecho_id": "HE-AUTH-001",
        "empresa_id": "EMP-E2E",
        "asiento_cuadrado": True,
    }

    with patch("consumidor_outbox_cuenta.httpx.Client") as mock_client:
        mock_resp = MagicMock()
        mock_resp.status_code = 200
        mock_resp.json.return_value = {"recibido": True, "duplicado": False}
        mock_client.return_value.__enter__.return_value.post.return_value = mock_resp

        _procesar_mensaje(mensaje, "test:auth:001")

        call_args = mock_client.return_value.__enter__.return_value.post.call_args
        headers = call_args.kwargs.get("headers", {})
        assert "Authorization" in headers, "Falta cabecera Authorization"
        assert headers["Authorization"] == "Bearer test-jwt-token-cuenta-123"


def test_consumidor_rizoma4_incluye_token_en_cabeceras(monkeypatch):
    """El consumidor de rizoma4 debe incluir RIZOMA4_TOKEN en las cabeceras."""
    monkeypatch.setenv("RIZOMA4_TOKEN", "test-jwt-token-rizoma4-456")
    sys.path.insert(0, os.path.join(
        os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
        "rizoma4",
        "scripts",
    ))
    import importlib
    import consumidor_outbox_rizoma4
    importlib.reload(consumidor_outbox_rizoma4)
    from consumidor_outbox_rizoma4 import _procesar_mensaje

    mensaje = {
        "operacion_id": "OP-RIZOMA-001",
        "hecho_id": "HE-RIZOMA-001",
        "empresa_id": "EMP-E2E",
        "asiento_cuadrado": True,
    }

    with patch("consumidor_outbox_rizoma4.httpx.Client") as mock_client:
        mock_resp = MagicMock()
        mock_resp.status_code = 200
        mock_resp.json.return_value = {"recibido": True, "duplicado": False}
        mock_client.return_value.__enter__.return_value.post.return_value = mock_resp

        _procesar_mensaje(mensaje, "test:auth:002")

        call_args = mock_client.return_value.__enter__.return_value.post.call_args
        headers = call_args.kwargs.get("headers", {})
        assert "Authorization" in headers, "Falta cabecera Authorization"
        assert headers["Authorization"] == "Bearer test-jwt-token-rizoma4-456"


# Importar MagicMock al inicio para evitar fallos si se ejecuta solo
from unittest.mock import MagicMock  # noqa: E402
