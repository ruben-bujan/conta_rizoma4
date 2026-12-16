# -*- coding: utf-8 -*-
"""
Persistencia cruzada conta-rizoma4 <-> rizoma4
===============================================

Utiliza PostgreSQL como almacén persistente, siguiendo el mismo patrón
que rizoma4/kernel/persistencia_v2.py (tablas con columnas JSONB para
datos complejos).

Tablas creadas:
  - entidades_contables
  - actores
  - hechos_economicos
  - lineas_asiento
  - representaciones_contables

Cada entidad se almacena como JSONB en una columna 'data', permitiendo
evolución del esquema sin migraciones constantes.
"""

from __future__ import annotations

import json
import uuid
from datetime import date, datetime
from decimal import Decimal
from typing import Any, Optional

import psycopg2
from psycopg2.extras import Json


def _json_default(valor: Any) -> Any:
    """Serializador JSON para tipos no estándar de Python."""
    if isinstance(valor, (datetime, date)):
        return valor.isoformat()
    if isinstance(valor, Decimal):
        return float(valor)
    if isinstance(valor, set):
        return sorted(valor)
    raise TypeError(f"No se puede serializar {type(valor).__name__}")


def _dumps(obj: Any) -> str:
    return json.dumps(obj, default=_json_default, ensure_ascii=False)


def _loads(texto: str | None) -> Any:
    if texto is None:
        return None
    return json.loads(texto)


class PersistenciaContabilidad:
    """
    Capa de persistencia PostgreSQL para el núcleo rizomático de contabilidad.

    Usa el mismo patrón que rizoma4/kernel/persistencia_v2.py:
    tablas con columnas JSONB para datos complejos, permitiendo
    evolucionar el esquema sin migraciones constantes.
    """

    def __init__(self, pg_url: str):
        self.pg_url = pg_url
        self._crear_tablas_si_no_existen()

    def _conectar(self):
        return psycopg2.connect(self.pg_url)

    def _crear_tablas_si_no_existen(self) -> None:
        """Crea las tablas de persistencia si no existen."""
        ddl = """
        CREATE TABLE IF NOT EXISTS entidades_contables (
            entidad_id VARCHAR(100) PRIMARY KEY,
            data JSONB NOT NULL,
            fecha_actualizacion TIMESTAMP NOT NULL DEFAULT NOW()
        );
        CREATE INDEX IF NOT EXISTS idx_entidades_contables_id ON entidades_contables(entidad_id);

        CREATE TABLE IF NOT EXISTS actores (
            actor_id VARCHAR(100) PRIMARY KEY,
            data JSONB NOT NULL,
            fecha_actualizacion TIMESTAMP NOT NULL DEFAULT NOW()
        );
        CREATE INDEX IF NOT EXISTS idx_actores_id ON actores(actor_id);

        CREATE TABLE IF NOT EXISTS hechos_economicos (
            hecho_id VARCHAR(100) PRIMARY KEY,
            entidad_id VARCHAR(100) NOT NULL,
            tipo VARCHAR(100) NOT NULL,
            estado_economico VARCHAR(50) NOT NULL,
            estado_epistemologico VARCHAR(50) NOT NULL,
            data JSONB NOT NULL,
            fecha_registro TIMESTAMP NOT NULL DEFAULT NOW()
        );
        CREATE INDEX IF NOT EXISTS idx_hechos_entidad ON hechos_economicos(entidad_id);
        CREATE INDEX IF NOT EXISTS idx_hechos_estado ON hechos_economicos(estado_epistemologico);

        CREATE TABLE IF NOT EXISTS representaciones_contables (
            representacion_id VARCHAR(100) PRIMARY KEY,
            hecho_id VARCHAR(100) NOT NULL,
            data JSONB NOT NULL,
            fecha_contable DATE,
            fecha_registro TIMESTAMP NOT NULL DEFAULT NOW()
        );
        CREATE INDEX IF NOT EXISTS idx_rep_hecho ON representaciones_contables(hecho_id);

        CREATE TABLE IF NOT EXISTS lineas_asiento (
            id SERIAL PRIMARY KEY,
            representacion_id VARCHAR(100) NOT NULL,
            cuenta VARCHAR(20) NOT NULL,
            debe_centimos BIGINT NOT NULL DEFAULT 0,
            haber_centimos BIGINT NOT NULL DEFAULT 0
        );
        CREATE INDEX IF NOT EXISTS idx_lineas_rep ON lineas_asiento(representacion_id);

        CREATE TABLE IF NOT EXISTS autorizaciones (
            autorizacion_id VARCHAR(100) PRIMARY KEY,
            data JSONB NOT NULL,
            fecha_registro TIMESTAMP NOT NULL DEFAULT NOW()
        );
        CREATE INDEX IF NOT EXISTS idx_aut_id ON autorizaciones(autorizacion_id);
        """

        with self._conectar() as conn:
            with conn.cursor() as cur:
                cur.execute(ddl)
            conn.commit()

    # ---------------------------------------------------------------
    # Entidades contables
    # ---------------------------------------------------------------
    def guardar_entidad(
        self, entidad_id: str, datos: dict, cur: Optional[Any] = None
    ) -> None:
        if cur is not None:
            cur.execute(
                """INSERT INTO entidades_contables (entidad_id, data)
                   VALUES (%s, %s)
                   ON CONFLICT (entidad_id) DO UPDATE
                       SET data = EXCLUDED.data,
                           fecha_actualizacion = NOW()""",
                (entidad_id, _dumps(datos)),
            )
            return
        with self._conectar() as conn:
            with conn.cursor() as cur_local:
                cur_local.execute(
                    """INSERT INTO entidades_contables (entidad_id, data)
                       VALUES (%s, %s)
                       ON CONFLICT (entidad_id) DO UPDATE
                           SET data = EXCLUDED.data,
                               fecha_actualizacion = NOW()""",
                    (entidad_id, _dumps(datos)),
                )
            conn.commit()

    def obtener_entidad(self, entidad_id: str) -> Optional[dict]:
        with self._conectar() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    "SELECT data FROM entidades_contables WHERE entidad_id = %s",
                    (entidad_id,),
                )
                fila = cur.fetchone()
                return _dumps(fila[0]) if fila else None

    def obtener_todas_entidades(self) -> list[dict]:
        with self._conectar() as conn:
            with conn.cursor() as cur:
                cur.execute("SELECT data FROM entidades_contables")
                return [_dumps(fila[0]) for fila in cur.fetchall()]

    # ---------------------------------------------------------------
    # Actores
    # ---------------------------------------------------------------
    def guardar_actor(
        self, actor_id: str, datos: dict, cur: Optional[Any] = None
    ) -> None:
        if cur is not None:
            cur.execute(
                """INSERT INTO actores (actor_id, data)
                   VALUES (%s, %s)
                   ON CONFLICT (actor_id) DO UPDATE
                       SET data = EXCLUDED.data,
                           fecha_actualizacion = NOW()""",
                (actor_id, _dumps(datos)),
            )
            return
        with self._conectar() as conn:
            with conn.cursor() as cur_local:
                cur_local.execute(
                    """INSERT INTO actores (actor_id, data)
                       VALUES (%s, %s)
                       ON CONFLICT (actor_id) DO UPDATE
                           SET data = EXCLUDED.data,
                               fecha_actualizacion = NOW()""",
                    (actor_id, _dumps(datos)),
                )
            conn.commit()

    def obtener_actor(self, actor_id: str) -> Optional[dict]:
        with self._conectar() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    "SELECT data FROM actores WHERE actor_id = %s",
                    (actor_id,),
                )
                fila = cur.fetchone()
                return _dumps(fila[0]) if fila else None

    def obtener_todos_actores(self) -> list[dict]:
        with self._conectar() as conn:
            with conn.cursor() as cur:
                cur.execute("SELECT data FROM actores")
                return [_dumps(fila[0]) for fila in cur.fetchall()]

    # ---------------------------------------------------------------
    # Hechos económicos
    # ---------------------------------------------------------------
    def guardar_hecho(
        self, hecho_id: str, datos: dict, cur: Optional[Any] = None
    ) -> None:
        if cur is not None:
            cur.execute(
                """INSERT INTO hechos_economicos
                   (hecho_id, entidad_id, tipo, estado_economico,
                    estado_epistemologico, data)
                   VALUES (%s, %s, %s, %s, %s, %s)
                   ON CONFLICT (hecho_id) DO UPDATE
                       SET data = EXCLUDED.data,
                           fecha_registro = NOW()""",
                (
                    hecho_id,
                    datos.get("entidad_id"),
                    datos.get("tipo"),
                    datos.get("estado_economico"),
                    datos.get("estado_epistemologico"),
                    _dumps(datos),
                ),
            )
            return
        with self._conectar() as conn:
            with conn.cursor() as cur_local:
                cur_local.execute(
                    """INSERT INTO hechos_economicos
                       (hecho_id, entidad_id, tipo, estado_economico,
                        estado_epistemologico, data)
                       VALUES (%s, %s, %s, %s, %s, %s)
                       ON CONFLICT (hecho_id) DO UPDATE
                           SET data = EXCLUDED.data,
                               fecha_registro = NOW()""",
                    (
                        hecho_id,
                        datos.get("entidad_id"),
                        datos.get("tipo"),
                        datos.get("estado_economico"),
                        datos.get("estado_epistemologico"),
                        _dumps(datos),
                    ),
                )
            conn.commit()

    def obtener_hecho(self, hecho_id: str) -> Optional[dict]:
        with self._conectar() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    "SELECT data FROM hechos_economicos WHERE hecho_id = %s",
                    (hecho_id,),
                )
                fila = cur.fetchone()
                return _dumps(fila[0]) if fila else None

    def obtener_todos_hechos(self) -> list[dict]:
        with self._conectar() as conn:
            with conn.cursor() as cur:
                cur.execute("SELECT data FROM hechos_economicos")
                return [_dumps(fila[0]) for fila in cur.fetchall()]

    # ---------------------------------------------------------------
    # Representaciones contables (asientos)
    # ---------------------------------------------------------------
    def guardar_representacion(
        self, representacion_id: str, datos: dict, cur: Optional[Any] = None
    ) -> None:
        if cur is not None:
            cur.execute(
                """INSERT INTO representaciones_contables
                   (representacion_id, hecho_id, data, fecha_contable)
                   VALUES (%s, %s, %s, %s)
                   ON CONFLICT (representacion_id) DO UPDATE
                       SET data = EXCLUDED.data,
                           fecha_registro = NOW()""",
                (
                    representacion_id,
                    datos.get("hecho_id"),
                    _dumps(datos),
                    datos.get("fecha_contable"),
                ),
            )
            return
        with self._conectar() as conn:
            with conn.cursor() as cur_local:
                cur_local.execute(
                    """INSERT INTO representaciones_contables
                       (representacion_id, hecho_id, data, fecha_contable)
                       VALUES (%s, %s, %s, %s)
                       ON CONFLICT (representacion_id) DO UPDATE
                           SET data = EXCLUDED.data,
                               fecha_registro = NOW()""",
                    (
                        representacion_id,
                        datos.get("hecho_id"),
                        _dumps(datos),
                        datos.get("fecha_contable"),
                    ),
                )
            conn.commit()

    def obtener_representacion(self, representacion_id: str) -> Optional[dict]:
        with self._conectar() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    "SELECT data FROM representaciones_contables WHERE representacion_id = %s",
                    (representacion_id,),
                )
                fila = cur.fetchone()
                return _dumps(fila[0]) if fila else None

    # ---------------------------------------------------------------
    # Líneas de asiento
    # ---------------------------------------------------------------
    def guardar_linea(
        self, representacion_id: str, linea_id: str,
        cuenta: str, debe_centimos: int,
        haber_centimos: int, cur: Optional[Any] = None
    ) -> None:
        if cur is not None:
            cur.execute(
                """INSERT INTO lineas_asiento
                   (representacion_id, cuenta, debe_centimos, haber_centimos)
                   VALUES (%s, %s, %s, %s)""",
                (representacion_id, cuenta, debe_centimos, haber_centimos),
            )
            return
        with self._conectar() as conn:
            with conn.cursor() as cur_local:
                cur_local.execute(
                    """INSERT INTO lineas_asiento
                       (representacion_id, cuenta, debe_centimos, haber_centimos)
                       VALUES (%s, %s, %s, %s)""",
                    (representacion_id, cuenta, debe_centimos, haber_centimos),
                )
            conn.commit()

    def obtener_lineas(self, representacion_id: str) -> list[dict]:
        with self._conectar() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    """SELECT cuenta, debe_centimos, haber_centimos
                       FROM lineas_asiento
                       WHERE representacion_id = %s""",
                    (representacion_id,),
                )
                return [
                    {"cuenta": r[0], "debe_centimos": r[1], "haber_centimos": r[2]}
                    for r in cur.fetchall()
                ]

    # ---------------------------------------------------------------
    # Autorizaciones
    # ---------------------------------------------------------------
    def guardar_autorizacion(self, autorizacion_id: str, datos: dict) -> None:
        with self._conectar() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    """INSERT INTO autorizaciones (autorizacion_id, data)
                       VALUES (%s, %s)
                       ON CONFLICT (autorizacion_id) DO UPDATE
                           SET data = EXCLUDED.data,
                               fecha_registro = NOW()""",
                    (autorizacion_id, _dumps(datos)),
                )
            conn.commit()

    def obtener_autorizacion(self, autorizacion_id: str) -> Optional[dict]:
        with self._conectar() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    "SELECT data FROM autorizaciones WHERE autorizacion_id = %s",
                    (autorizacion_id,),
                )
                fila = cur.fetchone()
                return _dumps(fila[0]) if fila else None

    # ---------------------------------------------------------------
    # Operaciones (vista combinada para API externa)
    # ---------------------------------------------------------------
    def listar_operaciones(self, estado: Optional[str] = None,
                           subdominio_iae: Optional[str] = None) -> list[dict]:
        """Devuelve operaciones con sus datos resumidos."""
        import json
        with self._conectar() as conn:
            with conn.cursor() as cur:
                query = """
                    SELECT h.hecho_id as operacion_id,
                           h.data
                    FROM hechos_economicos h
                    WHERE 1=1
                """
                params = []
                if estado:
                    query += " AND h.estado_economico = %s"
                    params.append(estado)
                if subdominio_iae:
                    query += " AND (h.data->>'subdominio_iae_codigo') = %s"
                    params.append(subdominio_iae)
                cur.execute(query, params)
                resultados = []
                for fila in cur.fetchall():
                    hecho_id = fila[0]
                    data = fila[1]
                    if isinstance(data, str):
                        try:
                            data = json.loads(data)
                        except (json.JSONDecodeError, TypeError):
                            data = {}
                    elif not isinstance(data, dict):
                        data = {}
                    op_id = hecho_id.replace("HE-OP-", "") if hecho_id.startswith("HE-OP-") else hecho_id
                    resultados.append({
                        "operacion_id": op_id,
                        **data,
                    })
                return resultados

    # ---------------------------------------------------------------
    # Outbox de sincronización con rizoma4
    # ---------------------------------------------------------------
    def guardar_evento_outbox(
        self,
        agregado_tipo: str,
        agregado_id: str,
        evento_tipo: str,
        payload: dict,
        idempotency_key: str,
        cur: Optional[Any] = None,
    ) -> None:
        if cur is not None:
            cur.execute(
                """
                INSERT INTO outbox_asientos
                    (agregado_tipo, agregado_id, evento_tipo, payload,
                     idempotency_key)
                VALUES (%s, %s, %s, %s, %s)
                ON CONFLICT (idempotency_key) DO NOTHING
                """,
                (
                    agregado_tipo,
                    agregado_id,
                    evento_tipo,
                    _dumps(payload),
                    idempotency_key,
                ),
            )
            return
        else:
            with self._conectar() as conn:
                with conn.cursor() as cur_local:
                    cur_local.execute(
                        """
                        INSERT INTO outbox_asientos
                            (agregado_tipo, agregado_id, evento_tipo, payload,
                             idempotency_key)
                        VALUES (%s, %s, %s, %s, %s)
                        ON CONFLICT (idempotency_key) DO NOTHING
                        """,
                        (
                            agregado_tipo,
                            agregado_id,
                            evento_tipo,
                            _dumps(payload),
                            idempotency_key,
                        ),
                    )
                conn.commit()
