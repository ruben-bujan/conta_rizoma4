# -*- coding: utf-8 -*-
"""Rate limiting con persistencia PostgreSQL y respaldo en memoria."""
import os

for _var, _valor in {
    "CONTA_PG_HOST": "localhost",
    "CONTA_PG_PORT": "5432",
    "CONTA_PG_USER": "test",
    "CONTA_PG_PASSWORD": "test",
    "CONTA_PG_DB": "test",
}.items():
    os.environ.setdefault(_var, _valor)

from conta_rizoma4.dominio.servicios.seguridad_operativa import (  # noqa: E402
    GestorSeguridadOperativa,
)


class _CursorFalso:
    def __init__(self, contador):
        self.contador = contador
        self.consultas = []
        self._resultado = None

    def __enter__(self):
        return self

    def __exit__(self, *args):
        return False

    def execute(self, sql, params=None):
        self.consultas.append((sql, params))
        if "RETURNING contador" in sql:
            self._resultado = (self.contador,)

    def fetchone(self):
        return self._resultado


class _ConexionFalsa:
    def __init__(self, contador):
        self.cursor_obj = _CursorFalso(contador)
        self.committed = False
        self.closed = False

    def cursor(self):
        return self.cursor_obj

    def commit(self):
        self.committed = True

    def rollback(self):
        pass

    def close(self):
        self.closed = True


def test_rate_limit_usa_postgres_y_compara_contador():
    gestor = GestorSeguridadOperativa()
    conn = _ConexionFalsa(contador=3)
    gestor._pg_conn = lambda: conn

    assert gestor.verificar_rate_limit("1.2.3.4", "/asientos", 1000.0, 60, 5) is True
    sql_insert = conn.cursor_obj.consultas[0][0]
    assert "INSERT INTO seguridad_rate_limit" in sql_insert
    assert "ON CONFLICT" in sql_insert
    assert conn.committed is True
    assert conn.closed is True

    conn2 = _ConexionFalsa(contador=6)
    gestor._pg_conn = lambda: conn2
    assert gestor.verificar_rate_limit("1.2.3.4", "/asientos", 1000.0, 60, 5) is False


def test_rate_limit_respaldo_en_memoria_sin_postgres():
    gestor = GestorSeguridadOperativa()
    gestor._pg_conn = lambda: None

    assert gestor.verificar_rate_limit("5.6.7.8", "/auth/login", 100.0, 60, 2) is True
    assert gestor.verificar_rate_limit("5.6.7.8", "/auth/login", 101.0, 60, 2) is True
    assert gestor.verificar_rate_limit("5.6.7.8", "/auth/login", 102.0, 60, 2) is False
