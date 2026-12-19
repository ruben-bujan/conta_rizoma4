# -*- coding: utf-8 -*-
"""Pruebas de contrato HTTP del cliente CONTA → RIZOMA4."""
from __future__ import annotations

from conta_rizoma4.api.rizoma4_client import ClienteRizoma4, Rizoma4Error


class RespuestaFalsa:
    def __init__(self, payload, status=200):
        self._payload = payload
        self.status_code = status
        self.text = "respuesta simulada"

    def raise_for_status(self):
        if self.status_code >= 400:
            import requests
            raise requests.HTTPError(self.text)

    def json(self):
        return self._payload


def test_listar_casos_usa_catalogo_y_token(monkeypatch):
    capturado = {}

    def request(method, url, headers=None, timeout=None, **kwargs):
        capturado.update(
            method=method, url=url, headers=headers, timeout=timeout, **kwargs
        )
        return RespuestaFalsa({"total": 1, "casos": [{"caso_id": "CASO_1"}]})

    monkeypatch.setattr("cliente.client.requests.request", request)
    cliente = ClienteRizoma4(base_url="http://rizoma.test", token="token-prueba")
    assert cliente.listar_casos() == [{"caso_id": "CASO_1"}]
    assert capturado["method"] == "GET"
    assert capturado["url"] == "http://rizoma.test/casos"
    assert capturado["headers"]["Authorization"] == "Bearer token-prueba"


def test_listar_casos_falla_con_error_http(monkeypatch):
    def request(*args, **kwargs):
        return RespuestaFalsa({}, status=503)

    monkeypatch.setattr("cliente.client.requests.request", request)
    try:
        ClienteRizoma4(base_url="http://rizoma.test").listar_casos()
    except Rizoma4Error:
        pass
    else:
        raise AssertionError("Se esperaba Rizoma4Error")


def test_subida_directa_cas_usa_contrato_de_conta(monkeypatch):
    capturado = {}

    def request(method, url, headers=None, timeout=None, **kwargs):
        capturado.update(
            method=method, url=url, headers=headers, timeout=timeout, **kwargs
        )
        return RespuestaFalsa({"hash_cas": "a" * 64})

    monkeypatch.setattr("cliente.client.requests.request", request)
    cliente = ClienteRizoma4(base_url="http://rizoma.test")
    resultado = cliente.subir_directo_cas(
        contenido=b"documento", nombre="factura.pdf", empresa_id="EMPRESA_1",
    )
    assert resultado["hash_cas"] == "a" * 64
    assert capturado["method"] == "POST"
    assert capturado["url"] == "http://rizoma.test/cas/subir"
    assert capturado["data"] == {"empresa_id": "EMPRESA_1", "nombre": "factura.pdf"}
    assert "contenido" in capturado["files"]
