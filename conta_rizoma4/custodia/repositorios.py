# -*- coding: utf-8 -*-
"""Repositorios de custodia: obras, operarios, leases, documentos."""
from __future__ import annotations

import os
import uuid
from datetime import datetime, timedelta
from typing import Optional

import psycopg
from psycopg.rows import dict_row

from .modelo import (
    Albaran, Certificado, Conductor, CustodiaError, Documento, Establecimiento,
    Flete, Lease, LineaOperacionSectorial, LineaPedido, Medicion, Obra,
    Operario, OperacionSectorial, PartidaPresupuesto, Pedido, Ruta,
    Subcontrata, UnidadOperativaSectorial, Vehiculo,
)

from ..dominio.entidades.ciencia import (
    LineaCiencia as _LineaCiencia, OperacionCiencia as _OperacionCiencia,
)
from ..dominio.entidades.clinico import (
    LineaClinico as _LineaClinico, OperacionClinico as _OperacionClinico,
)
from ..dominio.entidades.fiabilidad import (
    LineaFiabilidad as _LineaFiabilidad, OperacionFiabilidad as _OperacionFiabilidad,
)
from ..dominio.entidades.informatica import (
    LineaInformatica as _LineaInformatica, OperacionInformatica as _OperacionInformatica,
)
from ..dominio.entidades.juridico import (
    LineaJuridico as _LineaJuridico, OperacionJuridico as _OperacionJuridico,
)
from ..dominio.entidades.ganaderia import (
    LineaGanaderia as _LineaGanaderia, OperacionGanaderia as _OperacionGanaderia,
)
from ..dominio.entidades.energia import (
    LineaEnergia as _LineaEnergia, OperacionEnergia as _OperacionEnergia,
)
from ..dominio.entidades.industria_quimica import (
    LineaIndustriaQuimica as _LineaIndustriaQuimica, OperacionIndustriaQuimica as _OperacionIndustriaQuimica,
)
from ..dominio.entidades.industria_metales import (
    LineaIndustriaMetales as _LineaIndustriaMetales, OperacionIndustriaMetales as _OperacionIndustriaMetales,
)
from ..dominio.entidades.otras_manufactureras import (
    LineaOtrasManufactureras as _LineaOtrasManufactureras, OperacionOtrasManufactureras as _OperacionOtrasManufactureras,
)
from ..dominio.entidades.finanzas import (
    LineaFinanzas as _LineaFinanzas, OperacionFinanzas as _OperacionFinanzas,
)
from ..dominio.entidades.otros_servicios import (
    LineaOtrosServicios as _LineaOtrosServicios, OperacionOtrosServicios as _OperacionOtrosServicios,
)
from ..dominio.entidades.agricultura import (
    LineaAgricultura as _LineaAgricultura, OperacionAgricultura as _OperacionAgricultura,
)
from ..dominio.entidades.educacion import (
    LineaEducacion as _LineaEducacion, OperacionEducacion as _OperacionEducacion,
)
from ..dominio.entidades.sanidad_privada import (
    LineaSanidadPrivada as _LineaSanidadPrivada, OperacionSanidadPrivada as _OperacionSanidadPrivada,
)
from ..dominio.entidades.inmobiliario import (
    LineaInmobiliario as _LineaInmobiliario, OperacionInmobiliario as _OperacionInmobiliario,
)
from ..dominio.entidades.hosteleria import (
    LineaHosteleria as _LineaHosteleria, OperacionHosteleria as _OperacionHosteleria,
)
from ..dominio.entidades.logistica import (
    LineaLogistica as _LineaLogistica, OperacionLogistica as _OperacionLogistica,
)
from ..dominio.entidades.energia_renovable import (
    LineaEnergiaRenovable as _LineaEnergiaRenovable, OperacionEnergiaRenovable as _OperacionEnergiaRenovable,
)
from ..dominio.entidades.tecnologia_saas import (
    LineaTecnologiaSaaS as _LineaTecnologiaSaaS, OperacionTecnologiaSaaS as _OperacionTecnologiaSaaS,
)
from ..dominio.entidades.consultoria import (
    LineaConsultoria as _LineaConsultoria, OperacionConsultoria as _OperacionConsultoria,
)
from ..dominio.entidades.turismo import (
    LineaTurismo as _LineaTurismo, OperacionTurismo as _OperacionTurismo,
)
from ..dominio.entidades.proyecto import (
    TipoProyecto as _TipoProyecto, Proyecto as _Proyecto,
    ProyectoVersion as _ProyectoVersion, ProyectoObra as _ProyectoObra,
)
from ..dominio.entidades.organizacion import (
    Grupo as _Grupo, Central as _Central, Departamento as _Departamento,
    Division as _Division, Area as _Area, Delegacion as _Delegacion,
    GrupoObra as _GrupoObra, PuestoTrabajo as _PuestoTrabajo,
    ObraOrganizacion as _ObraOrganizacion,
)
from ..dominio.entidades.clasificacion import (
    Nivel0 as _Nivel0, Nivel1 as _Nivel1, Nivel2 as _Nivel2, Nivel3 as _Nivel3,
    Nivel4 as _Nivel4, Nivel5 as _Nivel5, Nivel6 as _Nivel6, Nivel7 as _Nivel7,
    ClasificacionConcepto as _ClasificacionConcepto,
)
from ..dominio.entidades.medicion_parametrizada import (
    TipoMedicion as _TipoMedicion, MedicionParametrizada as _MedicionParametrizada,
)


from ..config.postgresql import PG_URL


# ─── Obras ────────────────────────────────────────────────────────

class RepositorioObra:
    def __init__(self, pg_url: Optional[str] = None):
        self._url = pg_url or PG_URL

    def _conn(self):
        return psycopg.connect(self._url, row_factory=dict_row)

    def crear(self, obra: Obra) -> Obra:
        with self._conn() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    """INSERT INTO obras
                    (obra_id, empresa_id, nombre, cliente_nif,
                     presupuesto_centimos, fecha_inicio, fecha_fin,
                     estado, config_sync)
                    VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
                    ON CONFLICT (obra_id) DO NOTHING""",
                    (obra.obra_id, obra.empresa_id, obra.nombre,
                     obra.cliente_nif, obra.presupuesto_centimos,
                     obra.fecha_inicio, obra.fecha_fin, obra.estado,
                     psycopg.types.json.Jsonb(obra.config_sync)),
                )
            conn.commit()
        return obra

    def obtener(self, obra_id: str) -> Optional[dict]:
        with self._conn() as conn:
            with conn.cursor() as cur:
                cur.execute("SELECT * FROM obras WHERE obra_id = %s", (obra_id,))
                return cur.fetchone()

    def listar(self, empresa_id: str) -> list[dict]:
        with self._conn() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    "SELECT * FROM obras WHERE empresa_id = %s ORDER BY obra_id",
                    (empresa_id,),
                )
                return cur.fetchall()


# ─── Operarios ────────────────────────────────────────────────────

class RepositorioOperario:
    def __init__(self, pg_url: Optional[str] = None):
        self._url = pg_url or PG_URL

    def _conn(self):
        return psycopg.connect(self._url, row_factory=dict_row)

    def crear(self, op: Operario) -> Operario:
        with self._conn() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    """INSERT INTO operarios
                    (operario_id, empresa_id, nombre, rol, email,
                     certificado, activo)
                    VALUES (%s, %s, %s, %s, %s, %s, %s)
                    ON CONFLICT (operario_id) DO NOTHING""",
                    (op.operario_id, op.empresa_id, op.nombre, op.rol,
                     op.email, op.certificado, op.activo),
                )
            conn.commit()
        return op

    def obtener(self, operario_id: str) -> Optional[dict]:
        with self._conn() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    "SELECT * FROM operarios WHERE operario_id = %s",
                    (operario_id,),
                )
                return cur.fetchone()

    def listar(self, empresa_id: str) -> list[dict]:
        with self._conn() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    "SELECT * FROM operarios WHERE empresa_id = %s ORDER BY operario_id",
                    (empresa_id,),
                )
                return cur.fetchall()


# ─── Leases ───────────────────────────────────────────────────────

class RepositorioLease:
    def __init__(self, pg_url: Optional[str] = None):
        self._url = pg_url or PG_URL

    def _conn(self):
        return psycopg.connect(self._url, row_factory=dict_row)

    def solicitar(
        self, empresa_id: str, obra_id: Optional[str], tipo: str,
        operario: str, duracion_min: int = 1440,
    ) -> dict:
        """Reserva el siguiente índice libre. Devuelve el lease."""
        lease_id = str(uuid.uuid4())
        with self._conn() as conn:
            with conn.cursor() as cur:
                # Serializa la asignación por empresa: sin este bloqueo, dos
                # solicitudes concurrentes podrían reservar el mismo índice.
                cur.execute(
                    "SELECT pg_advisory_xact_lock(741522, hashtext(%s))",
                    (empresa_id,),
                )
                # 1. Siguiente índice libre: mayor que el último usado o reservado
                cur.execute(
                    """SELECT COALESCE(MAX(i), -1) + 1 AS siguiente FROM (
                        SELECT MAX(indice) AS i FROM asiento_contable
                        WHERE empresa_id = %s
                        UNION ALL
                        SELECT MAX(indice_reservado) AS i FROM leases
                        WHERE empresa_id = %s AND estado = 'CONCEDIDO'
                    ) sub""",
                    (empresa_id, empresa_id),
                )
                siguiente = cur.fetchone()["siguiente"]
                expira = datetime.now() + timedelta(minutes=duracion_min)
                cur.execute(
                    """INSERT INTO leases
                    (lease_id, empresa_id, obra_id, tipo, indice_reservado,
                     operario, estado, expira_en)
                    VALUES (%s, %s, %s, %s, %s, %s, 'CONCEDIDO', %s)
                    RETURNING *""",
                    (lease_id, empresa_id, obra_id, tipo, siguiente,
                     operario, expira),
                )
                lease = cur.fetchone()
            conn.commit()
        return lease

    def obtener(self, lease_id: str) -> Optional[dict]:
        with self._conn() as conn:
            with conn.cursor() as cur:
                cur.execute("SELECT * FROM leases WHERE lease_id = %s", (lease_id,))
                return cur.fetchone()

    def renovar(self, lease_id: str, duracion_min: int = 1440) -> dict:
        with self._conn() as conn:
            with conn.cursor() as cur:
                nueva_expira = datetime.now() + timedelta(minutes=duracion_min)
                cur.execute(
                    """UPDATE leases
                    SET expira_en = %s, renovado_en = NOW()
                    WHERE lease_id = %s AND estado = 'CONCEDIDO'
                    RETURNING *""",
                    (nueva_expira, lease_id),
                )
                lease = cur.fetchone()
                if lease is None:
                    raise CustodiaError(
                        f"Lease {lease_id} no encontrado o no está CONCEDIDO"
                    )
            conn.commit()
        return lease

    def cancelar(self, lease_id: str) -> None:
        with self._conn() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    "UPDATE leases SET estado = 'CANCELADO' WHERE lease_id = %s",
                    (lease_id,),
                )
            conn.commit()

    def marcar_usado(self, lease_id: str) -> None:
        with self._conn() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    "UPDATE leases SET estado = 'USADO', usado_en = NOW() WHERE lease_id = %s",
                    (lease_id,),
                )
            conn.commit()

    def expirar_antiguos(self) -> int:
        """Marca como EXPIRADO los leases caducados. Devuelve cuántos."""
        with self._conn() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    """UPDATE leases SET estado = 'EXPIRADO'
                    WHERE estado = 'CONCEDIDO' AND expira_en < NOW()"""
                )
                n = cur.rowcount
            conn.commit()
        return n


# ─── Documentos ───────────────────────────────────────────────────

class RepositorioDocumento:
    def __init__(self, pg_url: Optional[str] = None):
        self._url = pg_url or PG_URL

    def _conn(self):
        return psycopg.connect(self._url, row_factory=dict_row)

    def crear(
        self, empresa_id: str, hash_cas: str, tipo: str,
        obra_id: Optional[str] = None, nombre: Optional[str] = None,
        tamano_bytes: Optional[int] = None,
        subido_por: Optional[str] = None,
    ) -> dict:
        with self._conn() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    """INSERT INTO documentos
                    (empresa_id, obra_id, hash_cas, tipo, nombre,
                     tamano_bytes, subido_por)
                    VALUES (%s, %s, %s, %s, %s, %s, %s)
                    ON CONFLICT (empresa_id, hash_cas) DO NOTHING
                    RETURNING *""",
                    (empresa_id, obra_id, hash_cas, tipo, nombre,
                     tamano_bytes, subido_por),
                )
                doc = cur.fetchone()
                if doc is None:
                    cur.execute(
                        "SELECT * FROM documentos WHERE empresa_id = %s AND hash_cas = %s",
                        (empresa_id, hash_cas),
                    )
                    doc = cur.fetchone()
            conn.commit()
        return doc

    def obtener_por_hash(self, empresa_id: str, hash_cas: str) -> Optional[dict]:
        with self._conn() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    "SELECT * FROM documentos WHERE empresa_id = %s AND hash_cas = %s",
                    (empresa_id, hash_cas),
                )
                return cur.fetchone()


# ─── Partidas de presupuesto ──────────────────────────────────────────

class RepositorioPartida:
    def __init__(self, pg_url: Optional[str] = None):
        self._url = pg_url or PG_URL

    def _conn(self):
        return psycopg.connect(self._url, row_factory=dict_row)

    def crear(self, partida: PartidaPresupuesto) -> PartidaPresupuesto:
        with self._conn() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    """INSERT INTO partidas_presupuesto
                    (partida_id, actividad_id, codigo_capitulo, descripcion,
                     unidad_medida, cantidad_presupuestada,
                     precio_unitario_presupuesto, cantidad_ejecutada, estado)
                    VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
                    ON CONFLICT (partida_id) DO NOTHING""",
                    (partida.partida_id, partida.actividad_id, partida.codigo_capitulo,
                     partida.descripcion, partida.unidad_medida,
                     partida.cantidad_presupuestada_centimos,
                     partida.precio_unitario_presupuesto_centimos,
                     partida.cantidad_ejecutada_centimos, partida.estado),
                )
            conn.commit()
        return partida

    def obtener(self, partida_id: str) -> Optional[dict]:
        with self._conn() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    "SELECT * FROM partidas_presupuesto WHERE partida_id = %s",
                    (partida_id,),
                )
                return cur.fetchone()

    def listar_por_actividad(self, actividad_id: str) -> list[dict]:
        with self._conn() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    "SELECT * FROM partidas_presupuesto WHERE actividad_id = %s ORDER BY codigo_capitulo",
                    (actividad_id,),
                )
                return cur.fetchall()


# ─── Mediciones ───────────────────────────────────────────────────────

class RepositorioMedicion:
    def __init__(self, pg_url: Optional[str] = None):
        self._url = pg_url or PG_URL

    def _conn(self):
        return psycopg.connect(self._url, row_factory=dict_row)

    def crear(self, medicion: Medicion) -> Medicion:
        with self._conn() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    """INSERT INTO mediciones
                    (medicion_id, actividad_id, partida_id, cantidad_medida,
                     fecha_medicion, estado, observaciones)
                    VALUES (%s, %s, %s, %s, %s, %s, %s)
                    ON CONFLICT (medicion_id) DO NOTHING""",
                    (medicion.medicion_id, medicion.actividad_id, medicion.partida_id,
                     medicion.cantidad_medida_centimos, medicion.fecha_medicion,
                     medicion.estado, medicion.observaciones),
                )
            conn.commit()
        return medicion

    def obtener(self, medicion_id: str) -> Optional[dict]:
        with self._conn() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    "SELECT * FROM mediciones WHERE medicion_id = %s", (medicion_id,),
                )
                return cur.fetchone()

    def listar_por_actividad(self, actividad_id: str) -> list[dict]:
        with self._conn() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    "SELECT * FROM mediciones WHERE actividad_id = %s ORDER BY fecha_medicion DESC",
                    (actividad_id,),
                )
                return cur.fetchall()


# ─── Certificados ─────────────────────────────────────────────────────

class RepositorioCertificado:
    def __init__(self, pg_url: Optional[str] = None):
        self._url = pg_url or PG_URL

    def _conn(self):
        return psycopg.connect(self._url, row_factory=dict_row)

    def crear(self, certificado: Certificado) -> Certificado:
        with self._conn() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    """INSERT INTO certificados
                    (certificado_id, actividad_id, numero_certificado, fecha_emision,
                     importe_base, tipo_iva, fecha_vencimiento, estado,
                     motivo_no_facturacion, notas)
                    VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
                    ON CONFLICT (certificado_id) DO NOTHING""",
                    (certificado.certificado_id, certificado.actividad_id,
                     certificado.numero_certificado, certificado.fecha_emision,
                     certificado.importe_base_centimos, certificado.tipo_iva_centimos,
                     certificado.fecha_vencimiento, certificado.estado,
                     certificado.motivo_no_facturacion,
                     certificado.notas),
                )
            conn.commit()
        return certificado

    def obtener(self, certificado_id: str) -> Optional[dict]:
        with self._conn() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    "SELECT * FROM certificados WHERE certificado_id = %s",
                    (certificado_id,),
                )
                return cur.fetchone()

    def listar_por_actividad(self, actividad_id: str) -> list[dict]:
        with self._conn() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    "SELECT * FROM certificados WHERE actividad_id = %s ORDER BY fecha_emision DESC",
                    (actividad_id,),
                )
                return cur.fetchall()


# ─── Subcontratas ─────────────────────────────────────────────────────

class RepositorioSubcontrata:
    def __init__(self, pg_url: Optional[str] = None):
        self._url = pg_url or PG_URL

    def _conn(self):
        return psycopg.connect(self._url, row_factory=dict_row)

    def crear(self, subcontrata: Subcontrata) -> Subcontrata:
        with self._conn() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    """INSERT INTO subcontratas
                    (subcontrata_id, empresa_id, tercero_id, especialidad,
                     fecha_contrato, activo)
                    VALUES (%s, %s, %s, %s, %s, %s)
                    ON CONFLICT (subcontrata_id) DO NOTHING""",
                    (subcontrata.subcontrata_id, subcontrata.empresa_id,
                     subcontrata.tercero_id, subcontrata.especialidad,
                     subcontrata.fecha_contrato, subcontrata.activo),
                )
            conn.commit()
        return subcontrata

    def obtener(self, subcontrata_id: str) -> Optional[dict]:
        with self._conn() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    "SELECT * FROM subcontratas WHERE subcontrata_id = %s",
                    (subcontrata_id,),
                )
                return cur.fetchone()

    def listar(self, empresa_id: str) -> list[dict]:
        with self._conn() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    "SELECT * FROM subcontratas WHERE empresa_id = %s ORDER BY especialidad",
                    (empresa_id,),
                )
                return cur.fetchall()


# ─── Establecimientos ───────────────────────────────────────────────────

class RepositorioEstablecimiento:
    def __init__(self, pg_url: Optional[str] = None):
        self._url = pg_url or PG_URL

    def _conn(self):
        return psycopg.connect(self._url, row_factory=dict_row)

    def crear(self, establecimiento: Establecimiento) -> Establecimiento:
        with self._conn() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    """INSERT INTO establecimientos
                    (establecimiento_id, nombre, direccion, municipio,
                     codigo_postal, activo, subdominio_iae_codigo)
                    VALUES (%s, %s, %s, %s, %s, %s, %s)
                    ON CONFLICT (establecimiento_id) DO NOTHING""",
                    (establecimiento.establecimiento_id, establecimiento.nombre,
                     establecimiento.direccion, establecimiento.municipio,
                     establecimiento.codigo_postal, establecimiento.activo,
                     establecimiento.subdominio_iae_codigo),
                )
            conn.commit()
        return establecimiento

    def obtener(self, establecimiento_id: str) -> Optional[dict]:
        with self._conn() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    "SELECT * FROM establecimientos WHERE establecimiento_id = %s",
                    (establecimiento_id,),
                )
                return cur.fetchone()

    def listar(self, activo: bool | None = None) -> list[dict]:
        with self._conn() as conn:
            with conn.cursor() as cur:
                if activo is None:
                    cur.execute("SELECT * FROM establecimientos ORDER BY nombre")
                else:
                    cur.execute(
                        "SELECT * FROM establecimientos WHERE activo = %s ORDER BY nombre",
                        (activo,),
                    )
                return cur.fetchall()


# ─── Pedidos ────────────────────────────────────────────────────────────

class RepositorioPedido:
    def __init__(self, pg_url: Optional[str] = None):
        self._url = pg_url or PG_URL

    def _conn(self):
        return psycopg.connect(self._url, row_factory=dict_row)

    def crear(self, pedido: Pedido) -> Pedido:
        with self._conn() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    """INSERT INTO pedidos
                    (pedido_id, establecimiento_id, tercero_id, tipo,
                     fecha_pedido, estado, observaciones)
                    VALUES (%s, %s, %s, %s, %s, %s, %s)
                    ON CONFLICT (pedido_id) DO NOTHING""",
                    (pedido.pedido_id, pedido.establecimiento_id, pedido.tercero_id,
                     pedido.tipo, pedido.fecha_pedido, pedido.estado,
                     pedido.observaciones),
                )
            conn.commit()
        return pedido

    def obtener(self, pedido_id: str) -> Optional[dict]:
        with self._conn() as conn:
            with conn.cursor() as cur:
                cur.execute("SELECT * FROM pedidos WHERE pedido_id = %s", (pedido_id,))
                return cur.fetchone()

    def listar_por_establecimiento(self, establecimiento_id: str) -> list[dict]:
        with self._conn() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    "SELECT * FROM pedidos WHERE establecimiento_id = %s ORDER BY fecha_pedido DESC",
                    (establecimiento_id,),
                )
                return cur.fetchall()


# ─── Líneas de pedido ───────────────────────────────────────────────────

class RepositorioLineaPedido:
    def __init__(self, pg_url: Optional[str] = None):
        self._url = pg_url or PG_URL

    def _conn(self):
        return psycopg.connect(self._url, row_factory=dict_row)

    def crear(self, linea: LineaPedido) -> LineaPedido:
        with self._conn() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    """INSERT INTO lineas_pedido
                    (linea_id, pedido_id, producto, cantidad, precio_unitario,
                     tipo_iva)
                    VALUES (%s, %s, %s, %s, %s, %s)
                    ON CONFLICT (linea_id) DO NOTHING""",
                    (linea.linea_id, linea.pedido_id if hasattr(linea, 'pedido_id') else None,
                     linea.producto, linea.cantidad_centimos, linea.precio_unitario_centimos,
                     linea.tipo_iva_centimos),
                )
            conn.commit()
        return linea

    def listar_por_pedido(self, pedido_id: str) -> list[dict]:
        with self._conn() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    "SELECT * FROM lineas_pedido WHERE pedido_id = %s ORDER BY linea_id",
                    (pedido_id,),
                )
                return cur.fetchall()


# ─── Albaranes ──────────────────────────────────────────────────────────

class RepositorioAlbaran:
    def __init__(self, pg_url: Optional[str] = None):
        self._url = pg_url or PG_URL

    def _conn(self):
        return psycopg.connect(self._url, row_factory=dict_row)

    def crear(self, albaran: Albaran) -> Albaran:
        with self._conn() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    """INSERT INTO albaranes
                    (albaran_id, pedido_id, establecimiento_id, cliente_id,
                     fecha_emision, importe_base, tipo_iva, estado, observaciones)
                    VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
                    ON CONFLICT (albaran_id) DO NOTHING""",
                    (albaran.albaran_id, albaran.pedido_id, albaran.establecimiento_id,
                     albaran.cliente_id, albaran.fecha_emision, albaran.importe_base_centimos,
                     albaran.tipo_iva_centimos, albaran.estado, albaran.observaciones),
                )
            conn.commit()
        return albaran

    def obtener(self, albaran_id: str) -> Optional[dict]:
        with self._conn() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    "SELECT * FROM albaranes WHERE albaran_id = %s", (albaran_id,),
                )
                return cur.fetchone()

    def listar_por_pedido(self, pedido_id: str) -> list[dict]:
        with self._conn() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    "SELECT * FROM albaranes WHERE pedido_id = %s ORDER BY fecha_emision DESC",
                    (pedido_id,),
                )
                return cur.fetchall()

    def listar(self) -> list[dict]:
        with self._conn() as conn:
            with conn.cursor() as cur:
                cur.execute("SELECT * FROM albaranes ORDER BY fecha_emision DESC")
                return cur.fetchall()


# ─── Vehículos ──────────────────────────────────────────────────────────

class RepositorioVehiculo:
    def __init__(self, pg_url: Optional[str] = None):
        self._url = pg_url or PG_URL

    def _conn(self):
        return psycopg.connect(self._url, row_factory=dict_row)

    def crear(self, vehiculo: Vehiculo) -> Vehiculo:
        with self._conn() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    """INSERT INTO vehiculos
                    (vehiculo_id, matricula, marca, modelo, tipo, activo,
                     subdominio_iae_codigo)
                    VALUES (%s, %s, %s, %s, %s, %s, %s)
                    ON CONFLICT (vehiculo_id) DO NOTHING""",
                    (vehiculo.vehiculo_id, vehiculo.matricula, vehiculo.marca,
                     vehiculo.modelo, vehiculo.tipo, vehiculo.activo,
                     vehiculo.subdominio_iae_codigo),
                )
            conn.commit()
        return vehiculo

    def obtener(self, vehiculo_id: str) -> Optional[dict]:
        with self._conn() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    "SELECT * FROM vehiculos WHERE vehiculo_id = %s", (vehiculo_id,),
                )
                return cur.fetchone()

    def listar(self, activo: bool | None = None) -> list[dict]:
        with self._conn() as conn:
            with conn.cursor() as cur:
                if activo is None:
                    cur.execute("SELECT * FROM vehiculos ORDER BY matricula")
                else:
                    cur.execute(
                        "SELECT * FROM vehiculos WHERE activo = %s ORDER BY matricula",
                        (activo,),
                    )
                return cur.fetchall()


# ─── Conductores ────────────────────────────────────────────────────────

class RepositorioConductor:
    def __init__(self, pg_url: Optional[str] = None):
        self._url = pg_url or PG_URL

    def _conn(self):
        return psycopg.connect(self._url, row_factory=dict_row)

    def crear(self, conductor: Conductor) -> Conductor:
        with self._conn() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    """INSERT INTO conductores
                    (conductor_id, nombre, nif, licencia, activo)
                    VALUES (%s, %s, %s, %s, %s)
                    ON CONFLICT (conductor_id) DO NOTHING""",
                    (conductor.conductor_id, conductor.nombre, conductor.nif,
                     conductor.licencia, conductor.activo),
                )
            conn.commit()
        return conductor

    def obtener(self, conductor_id: str) -> Optional[dict]:
        with self._conn() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    "SELECT * FROM conductores WHERE conductor_id = %s", (conductor_id,),
                )
                return cur.fetchone()

    def listar(self, activo: bool | None = None) -> list[dict]:
        with self._conn() as conn:
            with conn.cursor() as cur:
                if activo is None:
                    cur.execute("SELECT * FROM conductores ORDER BY nombre")
                else:
                    cur.execute(
                        "SELECT * FROM conductores WHERE activo = %s ORDER BY nombre",
                        (activo,),
                    )
                return cur.fetchall()


# ─── Rutas ──────────────────────────────────────────────────────────────

class RepositorioRuta:
    def __init__(self, pg_url: Optional[str] = None):
        self._url = pg_url or PG_URL

    def _conn(self):
        return psycopg.connect(self._url, row_factory=dict_row)

    def crear(self, ruta: Ruta) -> Ruta:
        with self._conn() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    """INSERT INTO rutas
                    (ruta_id, origen, destino, distancia_km, activo)
                    VALUES (%s, %s, %s, %s, %s)
                    ON CONFLICT (ruta_id) DO NOTHING""",
                    (ruta.ruta_id, ruta.origen, ruta.destino,
                     ruta.distancia_km_centimos, ruta.activo),
                )
            conn.commit()
        return ruta

    def obtener(self, ruta_id: str) -> Optional[dict]:
        with self._conn() as conn:
            with conn.cursor() as cur:
                cur.execute("SELECT * FROM rutas WHERE ruta_id = %s", (ruta_id,))
                return cur.fetchone()

    def listar(self, activo: bool | None = None) -> list[dict]:
        with self._conn() as conn:
            with conn.cursor() as cur:
                if activo is None:
                    cur.execute("SELECT * FROM rutas ORDER BY origen, destino")
                else:
                    cur.execute(
                        "SELECT * FROM rutas WHERE activo = %s ORDER BY origen, destino",
                        (activo,),
                    )
                return cur.fetchall()


# ─── Fletes ─────────────────────────────────────────────────────────────

class RepositorioFlete:
    def __init__(self, pg_url: Optional[str] = None):
        self._url = pg_url or PG_URL

    def _conn(self):
        return psycopg.connect(self._url, row_factory=dict_row)

    def crear(self, flete: Flete) -> Flete:
        with self._conn() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    """INSERT INTO fletes
                    (flete_id, vehiculo_id, conductor_id, ruta_id, cliente_id,
                     fecha_servicio, importe_base, tipo_iva, estado, observaciones)
                    VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
                    ON CONFLICT (flete_id) DO NOTHING""",
                    (flete.flete_id, flete.vehiculo_id, flete.conductor_id,
                     flete.ruta_id, flete.cliente_id, flete.fecha_servicio,
                     flete.importe_base_centimos, flete.tipo_iva_centimos,
                     flete.estado, flete.observaciones),
                )
            conn.commit()
        return flete

    def obtener(self, flete_id: str) -> Optional[dict]:
        with self._conn() as conn:
            with conn.cursor() as cur:
                cur.execute("SELECT * FROM fletes WHERE flete_id = %s", (flete_id,))
                return cur.fetchone()

    def listar(self, estado: str | None = None) -> list[dict]:
        with self._conn() as conn:
            with conn.cursor() as cur:
                if estado is None:
                    cur.execute("SELECT * FROM fletes ORDER BY fecha_servicio DESC")
                else:
                    cur.execute(
                        "SELECT * FROM fletes WHERE estado = %s ORDER BY fecha_servicio DESC",
                        (estado,),
                    )
                return cur.fetchall()


# ─── Unidades operativas sectoriales ──────────────────────────────────────

class RepositorioUnidadOperativaSectorial:
    def __init__(self, pg_url: Optional[str] = None):
        self._url = pg_url or PG_URL

    def _conn(self):
        return psycopg.connect(self._url, row_factory=dict_row)

    def crear(self, unidad: UnidadOperativaSectorial) -> UnidadOperativaSectorial:
        with self._conn() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    """INSERT INTO unidades_operativas_sectoriales
                    (unidad_id, nombre, subdominio_iae_codigo, direccion,
                     municipio, codigo_postal, activo)
                    VALUES (%s, %s, %s, %s, %s, %s, %s)
                    ON CONFLICT (unidad_id) DO NOTHING""",
                    (unidad.unidad_id, unidad.nombre, unidad.subdominio_iae_codigo,
                     unidad.direccion, unidad.municipio, unidad.codigo_postal,
                     unidad.activo),
                )
            conn.commit()
        return unidad

    def obtener(self, unidad_id: str) -> Optional[dict]:
        with self._conn() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    "SELECT * FROM unidades_operativas_sectoriales WHERE unidad_id = %s",
                    (unidad_id,),
                )
                return cur.fetchone()

    def listar(self, subdominio_iae_codigo: str | None = None,
               activo: bool | None = None) -> list[dict]:
        with self._conn() as conn:
            with conn.cursor() as cur:
                condiciones = []
                params: list = []
                if subdominio_iae_codigo is not None:
                    condiciones.append("subdominio_iae_codigo = %s")
                    params.append(subdominio_iae_codigo)
                if activo is not None:
                    condiciones.append("activo = %s")
                    params.append(activo)
                sql = "SELECT * FROM unidades_operativas_sectoriales"
                if condiciones:
                    sql += " WHERE " + " AND ".join(condiciones)
                sql += " ORDER BY nombre"
                cur.execute(sql, tuple(params))
                return cur.fetchall()


# ─── Operaciones sectoriales ──────────────────────────────────────────────

class RepositorioOperacionSectorial:
    def __init__(self, pg_url: Optional[str] = None):
        self._url = pg_url or PG_URL

    def _conn(self):
        return psycopg.connect(self._url, row_factory=dict_row)

    def crear(self, operacion: OperacionSectorial) -> OperacionSectorial:
        with self._conn() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    """INSERT INTO operaciones_sectoriales
                    (operacion_id, unidad_id, tipo_operacion, tercero_id,
                     fecha, importe_base_centimos, tipo_iva_centimos, estado, observaciones)
                    VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
                    ON CONFLICT (operacion_id) DO NOTHING""",
                    (operacion.operacion_id, operacion.unidad_id,
                     operacion.tipo_operacion, operacion.tercero_id,
                     operacion.fecha, operacion.importe_base_centimos,
                     operacion.tipo_iva_centimos, operacion.estado,
                     operacion.observaciones),
                )
            conn.commit()
        return operacion

    def obtener(self, operacion_id: str) -> Optional[dict]:
        with self._conn() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    "SELECT * FROM operaciones_sectoriales WHERE operacion_id = %s",
                    (operacion_id,),
                )
                return cur.fetchone()

    def listar(self, unidad_id: str | None = None,
               estado: str | None = None) -> list[dict]:
        with self._conn() as conn:
            with conn.cursor() as cur:
                condiciones = []
                params: list = []
                if unidad_id is not None:
                    condiciones.append("unidad_id = %s")
                    params.append(unidad_id)
                if estado is not None:
                    condiciones.append("estado = %s")
                    params.append(estado)
                sql = "SELECT * FROM operaciones_sectoriales"
                if condiciones:
                    sql += " WHERE " + " AND ".join(condiciones)
                sql += " ORDER BY fecha DESC"
                cur.execute(sql, tuple(params))
                return cur.fetchall()


# ─── Líneas de operación sectorial ────────────────────────────────────────

class RepositorioLineaOperacionSectorial:
    def __init__(self, pg_url: Optional[str] = None):
        self._url = pg_url or PG_URL

    def _conn(self):
        return psycopg.connect(self._url, row_factory=dict_row)

    def crear(self, linea: LineaOperacionSectorial) -> LineaOperacionSectorial:
        with self._conn() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    """INSERT INTO lineas_operacion_sectorial
                    (linea_id, operacion_id, concepto, cantidad,
                     precio_unitario, tipo_iva)
                    VALUES (%s, %s, %s, %s, %s, %s)
                    ON CONFLICT (linea_id) DO NOTHING""",
                    (linea.linea_id, linea.operacion_id, linea.concepto,
                     linea.cantidad_centimos, linea.precio_unitario_centimos,
                     linea.tipo_iva_centimos),
                )
            conn.commit()
        return linea

    def listar_por_operacion(self, operacion_id: str) -> list[dict]:
        with self._conn() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    "SELECT * FROM lineas_operacion_sectorial WHERE operacion_id = %s ORDER BY linea_id",
                    (operacion_id,),
                )
                return cur.fetchall()


# ─── Operaciones de Ciencia ─────────────────────────────────────────────

class RepositorioOperacionCiencia:
    def __init__(self, pg_url: Optional[str] = None):
        self._url = pg_url or PG_URL

    def _conn(self):
        return psycopg.connect(self._url, row_factory=dict_row)

    def crear(self, operacion: _OperacionCiencia) -> _OperacionCiencia:
        with self._conn() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    """INSERT INTO operaciones_ciencia
                    (operacion_id, nombre, subdominio_iae_codigo, tipo_operacion,
                     tercero_id, fecha, importe_base_centimos, tipo_iva_centimos,
                     estado, observaciones, arquetipo_id)
                    VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
                    ON CONFLICT (operacion_id) DO NOTHING""",
                    (operacion.operacion_id, operacion.nombre,
                     operacion.subdominio_iae_codigo, operacion.tipo_operacion,
                     operacion.tercero_id, operacion.fecha,
                     operacion.importe_base_centimos, operacion.tipo_iva_centimos,
                     operacion.estado, operacion.observaciones,
                     operacion.arquetipo_id),
                )
            conn.commit()
        return operacion

    def obtener(self, operacion_id: str) -> Optional[dict]:
        with self._conn() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    "SELECT * FROM operaciones_ciencia WHERE operacion_id = %s",
                    (operacion_id,),
                )
                return cur.fetchone()

    def listar(self, estado: str | None = None) -> list[dict]:
        with self._conn() as conn:
            with conn.cursor() as cur:
                if estado is None:
                    cur.execute("SELECT * FROM operaciones_ciencia ORDER BY fecha DESC")
                else:
                    cur.execute(
                        "SELECT * FROM operaciones_ciencia WHERE estado = %s ORDER BY fecha DESC",
                        (estado,),
                    )
                return cur.fetchall()


class RepositorioLineaCiencia:
    def __init__(self, pg_url: Optional[str] = None):
        self._url = pg_url or PG_URL

    def _conn(self):
        return psycopg.connect(self._url, row_factory=dict_row)

    def crear(self, linea: _LineaCiencia) -> _LineaCiencia:
        with self._conn() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    """INSERT INTO lineas_ciencia
                    (linea_id, operacion_id, concepto, cantidad,
                     precio_unitario, tipo_iva)
                    VALUES (%s, %s, %s, %s, %s, %s)
                    ON CONFLICT (linea_id) DO NOTHING""",
                    (linea.linea_id, linea.operacion_id, linea.concepto,
                     linea.cantidad_centimos, linea.precio_unitario_centimos,
                     linea.tipo_iva_centimos),
                )
            conn.commit()
        return linea

    def listar_por_operacion(self, operacion_id: str) -> list[dict]:
        with self._conn() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    "SELECT * FROM lineas_ciencia WHERE operacion_id = %s ORDER BY linea_id",
                    (operacion_id,),
                )
                return cur.fetchall()


# ─── Operaciones de Clínico ─────────────────────────────────────────────

class RepositorioOperacionClinico:
    def __init__(self, pg_url: Optional[str] = None):
        self._url = pg_url or PG_URL

    def _conn(self):
        return psycopg.connect(self._url, row_factory=dict_row)

    def crear(self, operacion: _OperacionClinico) -> _OperacionClinico:
        with self._conn() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    """INSERT INTO operaciones_clinico
                    (operacion_id, nombre, subdominio_iae_codigo, tipo_operacion,
                     tercero_id, fecha, importe_base_centimos, tipo_iva_centimos,
                     estado, observaciones, arquetipo_id)
                    VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
                    ON CONFLICT (operacion_id) DO NOTHING""",
                    (operacion.operacion_id, operacion.nombre,
                     operacion.subdominio_iae_codigo, operacion.tipo_operacion,
                     operacion.tercero_id, operacion.fecha,
                     operacion.importe_base_centimos, operacion.tipo_iva_centimos,
                     operacion.estado, operacion.observaciones,
                     operacion.arquetipo_id),
                )
            conn.commit()
        return operacion

    def obtener(self, operacion_id: str) -> Optional[dict]:
        with self._conn() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    "SELECT * FROM operaciones_clinico WHERE operacion_id = %s",
                    (operacion_id,),
                )
                return cur.fetchone()

    def listar(self, estado: str | None = None) -> list[dict]:
        with self._conn() as conn:
            with conn.cursor() as cur:
                if estado is None:
                    cur.execute("SELECT * FROM operaciones_clinico ORDER BY fecha DESC")
                else:
                    cur.execute(
                        "SELECT * FROM operaciones_clinico WHERE estado = %s ORDER BY fecha DESC",
                        (estado,),
                    )
                return cur.fetchall()


class RepositorioLineaClinico:
    def __init__(self, pg_url: Optional[str] = None):
        self._url = pg_url or PG_URL

    def _conn(self):
        return psycopg.connect(self._url, row_factory=dict_row)

    def crear(self, linea: _LineaClinico) -> _LineaClinico:
        with self._conn() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    """INSERT INTO lineas_clinico
                    (linea_id, operacion_id, concepto, cantidad,
                     precio_unitario, tipo_iva)
                    VALUES (%s, %s, %s, %s, %s, %s)
                    ON CONFLICT (linea_id) DO NOTHING""",
                    (linea.linea_id, linea.operacion_id, linea.concepto,
                     linea.cantidad_centimos, linea.precio_unitario_centimos,
                     linea.tipo_iva_centimos),
                )
            conn.commit()
        return linea

    def listar_por_operacion(self, operacion_id: str) -> list[dict]:
        with self._conn() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    "SELECT * FROM lineas_clinico WHERE operacion_id = %s ORDER BY linea_id",
                    (operacion_id,),
                )
                return cur.fetchall()


# ─── Operaciones de Fiabilidad ──────────────────────────────────────────

class RepositorioOperacionFiabilidad:
    def __init__(self, pg_url: Optional[str] = None):
        self._url = pg_url or PG_URL

    def _conn(self):
        return psycopg.connect(self._url, row_factory=dict_row)

    def crear(self, operacion: _OperacionFiabilidad) -> _OperacionFiabilidad:
        with self._conn() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    """INSERT INTO operaciones_fiabilidad
                    (operacion_id, nombre, subdominio_iae_codigo, tipo_operacion,
                     tercero_id, fecha, importe_base_centimos, tipo_iva_centimos,
                     estado, observaciones, arquetipo_id)
                    VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
                    ON CONFLICT (operacion_id) DO NOTHING""",
                    (operacion.operacion_id, operacion.nombre,
                     operacion.subdominio_iae_codigo, operacion.tipo_operacion,
                     operacion.tercero_id, operacion.fecha,
                     operacion.importe_base_centimos, operacion.tipo_iva_centimos,
                     operacion.estado, operacion.observaciones,
                     operacion.arquetipo_id),
                )
            conn.commit()
        return operacion

    def obtener(self, operacion_id: str) -> Optional[dict]:
        with self._conn() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    "SELECT * FROM operaciones_fiabilidad WHERE operacion_id = %s",
                    (operacion_id,),
                )
                return cur.fetchone()

    def listar(self, estado: str | None = None) -> list[dict]:
        with self._conn() as conn:
            with conn.cursor() as cur:
                if estado is None:
                    cur.execute("SELECT * FROM operaciones_fiabilidad ORDER BY fecha DESC")
                else:
                    cur.execute(
                        "SELECT * FROM operaciones_fiabilidad WHERE estado = %s ORDER BY fecha DESC",
                        (estado,),
                    )
                return cur.fetchall()


class RepositorioLineaFiabilidad:
    def __init__(self, pg_url: Optional[str] = None):
        self._url = pg_url or PG_URL

    def _conn(self):
        return psycopg.connect(self._url, row_factory=dict_row)

    def crear(self, linea: _LineaFiabilidad) -> _LineaFiabilidad:
        with self._conn() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    """INSERT INTO lineas_fiabilidad
                    (linea_id, operacion_id, concepto, cantidad,
                     precio_unitario, tipo_iva)
                    VALUES (%s, %s, %s, %s, %s, %s)
                    ON CONFLICT (linea_id) DO NOTHING""",
                    (linea.linea_id, linea.operacion_id, linea.concepto,
                     linea.cantidad_centimos, linea.precio_unitario_centimos,
                     linea.tipo_iva_centimos),
                )
            conn.commit()
        return linea

    def listar_por_operacion(self, operacion_id: str) -> list[dict]:
        with self._conn() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    "SELECT * FROM lineas_fiabilidad WHERE operacion_id = %s ORDER BY linea_id",
                    (operacion_id,),
                )
                return cur.fetchall()


# ─── Operaciones de Informática ─────────────────────────────────────────

class RepositorioOperacionInformatica:
    def __init__(self, pg_url: Optional[str] = None):
        self._url = pg_url or PG_URL

    def _conn(self):
        return psycopg.connect(self._url, row_factory=dict_row)

    def crear(self, operacion: _OperacionInformatica) -> _OperacionInformatica:
        with self._conn() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    """INSERT INTO operaciones_informatica
                    (operacion_id, nombre, subdominio_iae_codigo, tipo_operacion,
                     tercero_id, fecha, importe_base_centimos, tipo_iva_centimos,
                     estado, observaciones, arquetipo_id)
                    VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
                    ON CONFLICT (operacion_id) DO NOTHING""",
                    (operacion.operacion_id, operacion.nombre,
                     operacion.subdominio_iae_codigo, operacion.tipo_operacion,
                     operacion.tercero_id, operacion.fecha,
                     operacion.importe_base_centimos, operacion.tipo_iva_centimos,
                     operacion.estado, operacion.observaciones,
                     operacion.arquetipo_id),
                )
            conn.commit()
        return operacion

    def obtener(self, operacion_id: str) -> Optional[dict]:
        with self._conn() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    "SELECT * FROM operaciones_informatica WHERE operacion_id = %s",
                    (operacion_id,),
                )
                return cur.fetchone()

    def listar(self, estado: str | None = None) -> list[dict]:
        with self._conn() as conn:
            with conn.cursor() as cur:
                if estado is None:
                    cur.execute("SELECT * FROM operaciones_informatica ORDER BY fecha DESC")
                else:
                    cur.execute(
                        "SELECT * FROM operaciones_informatica WHERE estado = %s ORDER BY fecha DESC",
                        (estado,),
                    )
                return cur.fetchall()


class RepositorioLineaInformatica:
    def __init__(self, pg_url: Optional[str] = None):
        self._url = pg_url or PG_URL

    def _conn(self):
        return psycopg.connect(self._url, row_factory=dict_row)

    def crear(self, linea: _LineaInformatica) -> _LineaInformatica:
        with self._conn() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    """INSERT INTO lineas_informatica
                    (linea_id, operacion_id, concepto, cantidad,
                     precio_unitario, tipo_iva)
                    VALUES (%s, %s, %s, %s, %s, %s)
                    ON CONFLICT (linea_id) DO NOTHING""",
                    (linea.linea_id, linea.operacion_id, linea.concepto,
                     linea.cantidad_centimos, linea.precio_unitario_centimos,
                     linea.tipo_iva_centimos),
                )
            conn.commit()
        return linea

    def listar_por_operacion(self, operacion_id: str) -> list[dict]:
        with self._conn() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    "SELECT * FROM lineas_informatica WHERE operacion_id = %s ORDER BY linea_id",
                    (operacion_id,),
                )
                return cur.fetchall()


# ─── Operaciones de Jurídico ────────────────────────────────────────────

class RepositorioOperacionJuridico:
    def __init__(self, pg_url: Optional[str] = None):
        self._url = pg_url or PG_URL

    def _conn(self):
        return psycopg.connect(self._url, row_factory=dict_row)

    def crear(self, operacion: _OperacionJuridico) -> _OperacionJuridico:
        with self._conn() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    """INSERT INTO operaciones_juridico
                    (operacion_id, nombre, subdominio_iae_codigo, tipo_operacion,
                     tercero_id, fecha, importe_base_centimos, tipo_iva_centimos,
                     estado, observaciones, arquetipo_id)
                    VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
                    ON CONFLICT (operacion_id) DO NOTHING""",
                    (operacion.operacion_id, operacion.nombre,
                     operacion.subdominio_iae_codigo, operacion.tipo_operacion,
                     operacion.tercero_id, operacion.fecha,
                     operacion.importe_base_centimos, operacion.tipo_iva_centimos,
                     operacion.estado, operacion.observaciones,
                     operacion.arquetipo_id),
                )
            conn.commit()
        return operacion

    def obtener(self, operacion_id: str) -> Optional[dict]:
        with self._conn() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    "SELECT * FROM operaciones_juridico WHERE operacion_id = %s",
                    (operacion_id,),
                )
                return cur.fetchone()

    def listar(self, estado: str | None = None) -> list[dict]:
        with self._conn() as conn:
            with conn.cursor() as cur:
                if estado is None:
                    cur.execute("SELECT * FROM operaciones_juridico ORDER BY fecha DESC")
                else:
                    cur.execute(
                        "SELECT * FROM operaciones_juridico WHERE estado = %s ORDER BY fecha DESC",
                        (estado,),
                    )
                return cur.fetchall()


class RepositorioLineaJuridico:
    def __init__(self, pg_url: Optional[str] = None):
        self._url = pg_url or PG_URL

    def _conn(self):
        return psycopg.connect(self._url, row_factory=dict_row)

    def crear(self, linea: _LineaJuridico) -> _LineaJuridico:
        with self._conn() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    """INSERT INTO lineas_juridico
                    (linea_id, operacion_id, concepto, cantidad,
                     precio_unitario, tipo_iva)
                    VALUES (%s, %s, %s, %s, %s, %s)
                    ON CONFLICT (linea_id) DO NOTHING""",
                    (linea.linea_id, linea.operacion_id, linea.concepto,
                     linea.cantidad_centimos, linea.precio_unitario_centimos,
                     linea.tipo_iva_centimos),
                )
            conn.commit()
        return linea

    def listar_por_operacion(self, operacion_id: str) -> list[dict]:
        with self._conn() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    "SELECT * FROM lineas_juridico WHERE operacion_id = %s ORDER BY linea_id",
                    (operacion_id,),
                )
                return cur.fetchall()


# ─── Operaciones de Ganadería independiente ──────────────────────────────

class RepositorioOperacionGanaderia:
    def __init__(self, pg_url: Optional[str] = None):
        self._url = pg_url or PG_URL

    def _conn(self):
        return psycopg.connect(self._url, row_factory=dict_row)

    def crear(self, operacion: _OperacionGanaderia) -> _OperacionGanaderia:
        with self._conn() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    """INSERT INTO operaciones_ganaderia
                    (operacion_id, nombre, subdominio_iae_codigo, tipo_operacion,
                     tercero_id, fecha, importe_base_centimos, tipo_iva_centimos,
                     estado, observaciones, arquetipo_id)
                    VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
                    ON CONFLICT (operacion_id) DO NOTHING""",
                    (operacion.operacion_id, operacion.nombre,
                     operacion.subdominio_iae_codigo, operacion.tipo_operacion,
                     operacion.tercero_id, operacion.fecha,
                     operacion.importe_base_centimos, operacion.tipo_iva_centimos,
                     operacion.estado, operacion.observaciones,
                     operacion.arquetipo_id),
                )
            conn.commit()
        return operacion

    def obtener(self, operacion_id: str) -> Optional[dict]:
        with self._conn() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    "SELECT * FROM operaciones_ganaderia WHERE operacion_id = %s",
                    (operacion_id,),
                )
                return cur.fetchone()

    def listar(self, estado: str | None = None) -> list[dict]:
        with self._conn() as conn:
            with conn.cursor() as cur:
                if estado is None:
                    cur.execute("SELECT * FROM operaciones_ganaderia ORDER BY fecha DESC")
                else:
                    cur.execute(
                        "SELECT * FROM operaciones_ganaderia WHERE estado = %s ORDER BY fecha DESC",
                        (estado,),
                    )
                return cur.fetchall()


class RepositorioLineaGanaderia:
    def __init__(self, pg_url: Optional[str] = None):
        self._url = pg_url or PG_URL

    def _conn(self):
        return psycopg.connect(self._url, row_factory=dict_row)

    def crear(self, linea: _LineaGanaderia) -> _LineaGanaderia:
        with self._conn() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    """INSERT INTO lineas_ganaderia
                    (linea_id, operacion_id, concepto, cantidad,
                     precio_unitario, tipo_iva)
                    VALUES (%s, %s, %s, %s, %s, %s)
                    ON CONFLICT (linea_id) DO NOTHING""",
                    (linea.linea_id, linea.operacion_id, linea.concepto,
                     linea.cantidad_centimos, linea.precio_unitario_centimos,
                     linea.tipo_iva_centimos),
                )
            conn.commit()
        return linea

    def listar_por_operacion(self, operacion_id: str) -> list[dict]:
        with self._conn() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    "SELECT * FROM lineas_ganaderia WHERE operacion_id = %s ORDER BY linea_id",
                    (operacion_id,),
                )
                return cur.fetchall()


# ─── Operaciones de Energía y agua ───────────────────────────────────────

class RepositorioOperacionEnergia:
    def __init__(self, pg_url: Optional[str] = None):
        self._url = pg_url or PG_URL

    def _conn(self):
        return psycopg.connect(self._url, row_factory=dict_row)

    def crear(self, operacion: _OperacionEnergia) -> _OperacionEnergia:
        with self._conn() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    """INSERT INTO operaciones_energia
                    (operacion_id, nombre, subdominio_iae_codigo, tipo_operacion,
                     tercero_id, fecha, importe_base_centimos, tipo_iva_centimos,
                     estado, observaciones, arquetipo_id)
                    VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
                    ON CONFLICT (operacion_id) DO NOTHING""",
                    (operacion.operacion_id, operacion.nombre,
                     operacion.subdominio_iae_codigo, operacion.tipo_operacion,
                     operacion.tercero_id, operacion.fecha,
                     operacion.importe_base_centimos, operacion.tipo_iva_centimos,
                     operacion.estado, operacion.observaciones,
                     operacion.arquetipo_id),
                )
            conn.commit()
        return operacion

    def obtener(self, operacion_id: str) -> Optional[dict]:
        with self._conn() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    "SELECT * FROM operaciones_energia WHERE operacion_id = %s",
                    (operacion_id,),
                )
                return cur.fetchone()

    def listar(self, estado: str | None = None) -> list[dict]:
        with self._conn() as conn:
            with conn.cursor() as cur:
                if estado is None:
                    cur.execute("SELECT * FROM operaciones_energia ORDER BY fecha DESC")
                else:
                    cur.execute(
                        "SELECT * FROM operaciones_energia WHERE estado = %s ORDER BY fecha DESC",
                        (estado,),
                    )
                return cur.fetchall()


class RepositorioLineaEnergia:
    def __init__(self, pg_url: Optional[str] = None):
        self._url = pg_url or PG_URL

    def _conn(self):
        return psycopg.connect(self._url, row_factory=dict_row)

    def crear(self, linea: _LineaEnergia) -> _LineaEnergia:
        with self._conn() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    """INSERT INTO lineas_energia
                    (linea_id, operacion_id, concepto, cantidad,
                     precio_unitario, tipo_iva)
                    VALUES (%s, %s, %s, %s, %s, %s)
                    ON CONFLICT (linea_id) DO NOTHING""",
                    (linea.linea_id, linea.operacion_id, linea.concepto,
                     linea.cantidad_centimos, linea.precio_unitario_centimos,
                     linea.tipo_iva_centimos),
                )
            conn.commit()
        return linea

    def listar_por_operacion(self, operacion_id: str) -> list[dict]:
        with self._conn() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    "SELECT * FROM lineas_energia WHERE operacion_id = %s ORDER BY linea_id",
                    (operacion_id,),
                )
                return cur.fetchall()


# ─── Operaciones de Industria química ────────────────────────────────────

class RepositorioOperacionIndustriaQuimica:
    def __init__(self, pg_url: Optional[str] = None):
        self._url = pg_url or PG_URL

    def _conn(self):
        return psycopg.connect(self._url, row_factory=dict_row)

    def crear(self, operacion: _OperacionIndustriaQuimica) -> _OperacionIndustriaQuimica:
        with self._conn() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    """INSERT INTO operaciones_industria_quimica
                    (operacion_id, nombre, subdominio_iae_codigo, tipo_operacion,
                     tercero_id, fecha, importe_base_centimos, tipo_iva_centimos,
                     estado, observaciones, arquetipo_id)
                    VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
                    ON CONFLICT (operacion_id) DO NOTHING""",
                    (operacion.operacion_id, operacion.nombre,
                     operacion.subdominio_iae_codigo, operacion.tipo_operacion,
                     operacion.tercero_id, operacion.fecha,
                     operacion.importe_base_centimos, operacion.tipo_iva_centimos,
                     operacion.estado, operacion.observaciones,
                     operacion.arquetipo_id),
                )
            conn.commit()
        return operacion

    def obtener(self, operacion_id: str) -> Optional[dict]:
        with self._conn() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    "SELECT * FROM operaciones_industria_quimica WHERE operacion_id = %s",
                    (operacion_id,),
                )
                return cur.fetchone()

    def listar(self, estado: str | None = None) -> list[dict]:
        with self._conn() as conn:
            with conn.cursor() as cur:
                if estado is None:
                    cur.execute("SELECT * FROM operaciones_industria_quimica ORDER BY fecha DESC")
                else:
                    cur.execute(
                        "SELECT * FROM operaciones_industria_quimica WHERE estado = %s ORDER BY fecha DESC",
                        (estado,),
                    )
                return cur.fetchall()


class RepositorioLineaIndustriaQuimica:
    def __init__(self, pg_url: Optional[str] = None):
        self._url = pg_url or PG_URL

    def _conn(self):
        return psycopg.connect(self._url, row_factory=dict_row)

    def crear(self, linea: _LineaIndustriaQuimica) -> _LineaIndustriaQuimica:
        with self._conn() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    """INSERT INTO lineas_industria_quimica
                    (linea_id, operacion_id, concepto, cantidad,
                     precio_unitario, tipo_iva)
                    VALUES (%s, %s, %s, %s, %s, %s)
                    ON CONFLICT (linea_id) DO NOTHING""",
                    (linea.linea_id, linea.operacion_id, linea.concepto,
                     linea.cantidad_centimos, linea.precio_unitario_centimos,
                     linea.tipo_iva_centimos),
                )
            conn.commit()
        return linea

    def listar_por_operacion(self, operacion_id: str) -> list[dict]:
        with self._conn() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    "SELECT * FROM lineas_industria_quimica WHERE operacion_id = %s ORDER BY linea_id",
                    (operacion_id,),
                )
                return cur.fetchall()


# ─── Operaciones de Industrias de metales ────────────────────────────────

class RepositorioOperacionIndustriaMetales:
    def __init__(self, pg_url: Optional[str] = None):
        self._url = pg_url or PG_URL

    def _conn(self):
        return psycopg.connect(self._url, row_factory=dict_row)

    def crear(self, operacion: _OperacionIndustriaMetales) -> _OperacionIndustriaMetales:
        with self._conn() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    """INSERT INTO operaciones_industria_metales
                    (operacion_id, nombre, subdominio_iae_codigo, tipo_operacion,
                     tercero_id, fecha, importe_base_centimos, tipo_iva_centimos,
                     estado, observaciones, arquetipo_id)
                    VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
                    ON CONFLICT (operacion_id) DO NOTHING""",
                    (operacion.operacion_id, operacion.nombre,
                     operacion.subdominio_iae_codigo, operacion.tipo_operacion,
                     operacion.tercero_id, operacion.fecha,
                     operacion.importe_base_centimos, operacion.tipo_iva_centimos,
                     operacion.estado, operacion.observaciones,
                     operacion.arquetipo_id),
                )
            conn.commit()
        return operacion

    def obtener(self, operacion_id: str) -> Optional[dict]:
        with self._conn() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    "SELECT * FROM operaciones_industria_metales WHERE operacion_id = %s",
                    (operacion_id,),
                )
                return cur.fetchone()

    def listar(self, estado: str | None = None) -> list[dict]:
        with self._conn() as conn:
            with conn.cursor() as cur:
                if estado is None:
                    cur.execute("SELECT * FROM operaciones_industria_metales ORDER BY fecha DESC")
                else:
                    cur.execute(
                        "SELECT * FROM operaciones_industria_metales WHERE estado = %s ORDER BY fecha DESC",
                        (estado,),
                    )
                return cur.fetchall()


class RepositorioLineaIndustriaMetales:
    def __init__(self, pg_url: Optional[str] = None):
        self._url = pg_url or PG_URL

    def _conn(self):
        return psycopg.connect(self._url, row_factory=dict_row)

    def crear(self, linea: _LineaIndustriaMetales) -> _LineaIndustriaMetales:
        with self._conn() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    """INSERT INTO lineas_industria_metales
                    (linea_id, operacion_id, concepto, cantidad,
                     precio_unitario, tipo_iva)
                    VALUES (%s, %s, %s, %s, %s, %s)
                    ON CONFLICT (linea_id) DO NOTHING""",
                    (linea.linea_id, linea.operacion_id, linea.concepto,
                     linea.cantidad_centimos, linea.precio_unitario_centimos,
                     linea.tipo_iva_centimos),
                )
            conn.commit()
        return linea

    def listar_por_operacion(self, operacion_id: str) -> list[dict]:
        with self._conn() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    "SELECT * FROM lineas_industria_metales WHERE operacion_id = %s ORDER BY linea_id",
                    (operacion_id,),
                )
                return cur.fetchall()


# ─── Operaciones de Otras manufactureras ─────────────────────────────────

class RepositorioOperacionOtrasManufactureras:
    def __init__(self, pg_url: Optional[str] = None):
        self._url = pg_url or PG_URL

    def _conn(self):
        return psycopg.connect(self._url, row_factory=dict_row)

    def crear(self, operacion: _OperacionOtrasManufactureras) -> _OperacionOtrasManufactureras:
        with self._conn() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    """INSERT INTO operaciones_otras_manufactureras
                    (operacion_id, nombre, subdominio_iae_codigo, tipo_operacion,
                     tercero_id, fecha, importe_base_centimos, tipo_iva_centimos,
                     estado, observaciones, arquetipo_id)
                    VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
                    ON CONFLICT (operacion_id) DO NOTHING""",
                    (operacion.operacion_id, operacion.nombre,
                     operacion.subdominio_iae_codigo, operacion.tipo_operacion,
                     operacion.tercero_id, operacion.fecha,
                     operacion.importe_base_centimos, operacion.tipo_iva_centimos,
                     operacion.estado, operacion.observaciones,
                     operacion.arquetipo_id),
                )
            conn.commit()
        return operacion

    def obtener(self, operacion_id: str) -> Optional[dict]:
        with self._conn() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    "SELECT * FROM operaciones_otras_manufactureras WHERE operacion_id = %s",
                    (operacion_id,),
                )
                return cur.fetchone()

    def listar(self, estado: str | None = None) -> list[dict]:
        with self._conn() as conn:
            with conn.cursor() as cur:
                if estado is None:
                    cur.execute("SELECT * FROM operaciones_otras_manufactureras ORDER BY fecha DESC")
                else:
                    cur.execute(
                        "SELECT * FROM operaciones_otras_manufactureras WHERE estado = %s ORDER BY fecha DESC",
                        (estado,),
                    )
                return cur.fetchall()


class RepositorioLineaOtrasManufactureras:
    def __init__(self, pg_url: Optional[str] = None):
        self._url = pg_url or PG_URL

    def _conn(self):
        return psycopg.connect(self._url, row_factory=dict_row)

    def crear(self, linea: _LineaOtrasManufactureras) -> _LineaOtrasManufactureras:
        with self._conn() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    """INSERT INTO lineas_otras_manufactureras
                    (linea_id, operacion_id, concepto, cantidad,
                     precio_unitario, tipo_iva)
                    VALUES (%s, %s, %s, %s, %s, %s)
                    ON CONFLICT (linea_id) DO NOTHING""",
                    (linea.linea_id, linea.operacion_id, linea.concepto,
                     linea.cantidad_centimos, linea.precio_unitario_centimos,
                     linea.tipo_iva_centimos),
                )
            conn.commit()
        return linea

    def listar_por_operacion(self, operacion_id: str) -> list[dict]:
        with self._conn() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    "SELECT * FROM lineas_otras_manufactureras WHERE operacion_id = %s ORDER BY linea_id",
                    (operacion_id,),
                )
                return cur.fetchall()


# ─── Operaciones de Finanzas y seguros ───────────────────────────────────

class RepositorioOperacionFinanzas:
    def __init__(self, pg_url: Optional[str] = None):
        self._url = pg_url or PG_URL

    def _conn(self):
        return psycopg.connect(self._url, row_factory=dict_row)

    def crear(self, operacion: _OperacionFinanzas) -> _OperacionFinanzas:
        with self._conn() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    """INSERT INTO operaciones_finanzas
                    (operacion_id, nombre, subdominio_iae_codigo, tipo_operacion,
                     tercero_id, fecha, importe_base_centimos, tipo_iva_centimos,
                     estado, observaciones, arquetipo_id)
                    VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
                    ON CONFLICT (operacion_id) DO NOTHING""",
                    (operacion.operacion_id, operacion.nombre,
                     operacion.subdominio_iae_codigo, operacion.tipo_operacion,
                     operacion.tercero_id, operacion.fecha,
                     operacion.importe_base_centimos, operacion.tipo_iva_centimos,
                     operacion.estado, operacion.observaciones,
                     operacion.arquetipo_id),
                )
            conn.commit()
        return operacion

    def obtener(self, operacion_id: str) -> Optional[dict]:
        with self._conn() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    "SELECT * FROM operaciones_finanzas WHERE operacion_id = %s",
                    (operacion_id,),
                )
                return cur.fetchone()

    def listar(self, estado: str | None = None) -> list[dict]:
        with self._conn() as conn:
            with conn.cursor() as cur:
                if estado is None:
                    cur.execute("SELECT * FROM operaciones_finanzas ORDER BY fecha DESC")
                else:
                    cur.execute(
                        "SELECT * FROM operaciones_finanzas WHERE estado = %s ORDER BY fecha DESC",
                        (estado,),
                    )
                return cur.fetchall()


class RepositorioLineaFinanzas:
    def __init__(self, pg_url: Optional[str] = None):
        self._url = pg_url or PG_URL

    def _conn(self):
        return psycopg.connect(self._url, row_factory=dict_row)

    def crear(self, linea: _LineaFinanzas) -> _LineaFinanzas:
        with self._conn() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    """INSERT INTO lineas_finanzas
                    (linea_id, operacion_id, concepto, cantidad,
                     precio_unitario, tipo_iva)
                    VALUES (%s, %s, %s, %s, %s, %s)
                    ON CONFLICT (linea_id) DO NOTHING""",
                    (linea.linea_id, linea.operacion_id, linea.concepto,
                     linea.cantidad_centimos, linea.precio_unitario_centimos,
                     linea.tipo_iva_centimos),
                )
            conn.commit()
        return linea

    def listar_por_operacion(self, operacion_id: str) -> list[dict]:
        with self._conn() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    "SELECT * FROM lineas_finanzas WHERE operacion_id = %s ORDER BY linea_id",
                    (operacion_id,),
                )
                return cur.fetchall()


# ─── Operaciones de Otros servicios ──────────────────────────────────────

class RepositorioOperacionOtrosServicios:
    def __init__(self, pg_url: Optional[str] = None):
        self._url = pg_url or PG_URL

    def _conn(self):
        return psycopg.connect(self._url, row_factory=dict_row)

    def crear(self, operacion: _OperacionOtrosServicios) -> _OperacionOtrosServicios:
        with self._conn() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    """INSERT INTO operaciones_otros_servicios
                    (operacion_id, nombre, subdominio_iae_codigo, tipo_operacion,
                     tercero_id, fecha, importe_base_centimos, tipo_iva_centimos,
                     estado, observaciones, arquetipo_id)
                    VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
                    ON CONFLICT (operacion_id) DO NOTHING""",
                    (operacion.operacion_id, operacion.nombre,
                     operacion.subdominio_iae_codigo, operacion.tipo_operacion,
                     operacion.tercero_id, operacion.fecha,
                     operacion.importe_base_centimos, operacion.tipo_iva_centimos,
                     operacion.estado, operacion.observaciones,
                     operacion.arquetipo_id),
                )
            conn.commit()
        return operacion

    def obtener(self, operacion_id: str) -> Optional[dict]:
        with self._conn() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    "SELECT * FROM operaciones_otros_servicios WHERE operacion_id = %s",
                    (operacion_id,),
                )
                return cur.fetchone()

    def listar(self, estado: str | None = None) -> list[dict]:
        with self._conn() as conn:
            with conn.cursor() as cur:
                if estado is None:
                    cur.execute("SELECT * FROM operaciones_otros_servicios ORDER BY fecha DESC")
                else:
                    cur.execute(
                        "SELECT * FROM operaciones_otros_servicios WHERE estado = %s ORDER BY fecha DESC",
                        (estado,),
                    )
                return cur.fetchall()


class RepositorioLineaOtrosServicios:
    def __init__(self, pg_url: Optional[str] = None):
        self._url = pg_url or PG_URL

    def _conn(self):
        return psycopg.connect(self._url, row_factory=dict_row)

    def crear(self, linea: _LineaOtrosServicios) -> _LineaOtrosServicios:
        with self._conn() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    """INSERT INTO lineas_otros_servicios
                    (linea_id, operacion_id, concepto, cantidad,
                     precio_unitario, tipo_iva)
                    VALUES (%s, %s, %s, %s, %s, %s)
                    ON CONFLICT (linea_id) DO NOTHING""",
                    (linea.linea_id, linea.operacion_id, linea.concepto,
                     linea.cantidad_centimos, linea.precio_unitario_centimos,
                     linea.tipo_iva_centimos),
                )
            conn.commit()
        return linea

    def listar_por_operacion(self, operacion_id: str) -> list[dict]:
        with self._conn() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    "SELECT * FROM lineas_otros_servicios WHERE operacion_id = %s ORDER BY linea_id",
                    (operacion_id,),
                )
                return cur.fetchall()


# ─── Operaciones de Agricultura ────────────────────────────────────────────

class RepositorioOperacionAgricultura:
    def __init__(self, pg_url: Optional[str] = None):
        self._url = pg_url or PG_URL

    def _conn(self):
        return psycopg.connect(self._url, row_factory=dict_row)

    def crear(self, operacion: _OperacionAgricultura) -> _OperacionAgricultura:
        with self._conn() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    """INSERT INTO operaciones_agricultura
                    (operacion_id, nombre, subdominio_iae_codigo, tipo_operacion,
                     tercero_id, fecha, importe_base_centimos, tipo_iva_centimos,
                     estado, observaciones, arquetipo_id)
                    VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
                    ON CONFLICT (operacion_id) DO NOTHING""",
                    (operacion.operacion_id, operacion.nombre,
                     operacion.subdominio_iae_codigo, operacion.tipo_operacion,
                     operacion.tercero_id, operacion.fecha,
                     operacion.importe_base_centimos, operacion.tipo_iva_centimos,
                     operacion.estado, operacion.observaciones,
                     operacion.arquetipo_id),
                )
            conn.commit()
        return operacion

    def obtener(self, operacion_id: str) -> Optional[dict]:
        with self._conn() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    "SELECT * FROM operaciones_agricultura WHERE operacion_id = %s",
                    (operacion_id,),
                )
                return cur.fetchone()

    def listar(self, estado: str | None = None) -> list[dict]:
        with self._conn() as conn:
            with conn.cursor() as cur:
                if estado is None:
                    cur.execute("SELECT * FROM operaciones_agricultura ORDER BY fecha DESC")
                else:
                    cur.execute(
                        "SELECT * FROM operaciones_agricultura WHERE estado = %s ORDER BY fecha DESC",
                        (estado,),
                    )
                return cur.fetchall()


class RepositorioLineaAgricultura:
    def __init__(self, pg_url: Optional[str] = None):
        self._url = pg_url or PG_URL

    def _conn(self):
        return psycopg.connect(self._url, row_factory=dict_row)

    def crear(self, linea: _LineaAgricultura) -> _LineaAgricultura:
        with self._conn() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    """INSERT INTO lineas_agricultura
                    (linea_id, operacion_id, concepto, cantidad,
                     precio_unitario, tipo_iva)
                    VALUES (%s, %s, %s, %s, %s, %s)
                    ON CONFLICT (linea_id) DO NOTHING""",
                    (linea.linea_id, linea.operacion_id, linea.concepto,
                     linea.cantidad_centimos, linea.precio_unitario_centimos,
                     linea.tipo_iva_centimos),
                )
            conn.commit()
        return linea

    def listar_por_operacion(self, operacion_id: str) -> list[dict]:
        with self._conn() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    "SELECT * FROM lineas_agricultura WHERE operacion_id = %s ORDER BY linea_id",
                    (operacion_id,),
                )
                return cur.fetchall()


# ─── Operaciones de Educación ────────────────────────────────────────────

class RepositorioOperacionEducacion:
    def __init__(self, pg_url: Optional[str] = None):
        self._url = pg_url or PG_URL

    def _conn(self):
        return psycopg.connect(self._url, row_factory=dict_row)

    def crear(self, operacion: _OperacionEducacion) -> _OperacionEducacion:
        with self._conn() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    """INSERT INTO operaciones_educacion
                    (operacion_id, nombre, subdominio_iae_codigo, tipo_operacion,
                     tercero_id, fecha, importe_base_centimos, tipo_iva_centimos,
                     estado, observaciones, arquetipo_id)
                    VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
                    ON CONFLICT (operacion_id) DO NOTHING""",
                    (operacion.operacion_id, operacion.nombre,
                     operacion.subdominio_iae_codigo, operacion.tipo_operacion,
                     operacion.tercero_id, operacion.fecha,
                     operacion.importe_base_centimos, operacion.tipo_iva_centimos,
                     operacion.estado, operacion.observaciones,
                     operacion.arquetipo_id),
                )
            conn.commit()
        return operacion

    def obtener(self, operacion_id: str) -> Optional[dict]:
        with self._conn() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    "SELECT * FROM operaciones_educacion WHERE operacion_id = %s",
                    (operacion_id,),
                )
                return cur.fetchone()

    def listar(self, estado: str | None = None) -> list[dict]:
        with self._conn() as conn:
            with conn.cursor() as cur:
                if estado is None:
                    cur.execute("SELECT * FROM operaciones_educacion ORDER BY fecha DESC")
                else:
                    cur.execute(
                        "SELECT * FROM operaciones_educacion WHERE estado = %s ORDER BY fecha DESC",
                        (estado,),
                    )
                return cur.fetchall()


class RepositorioLineaEducacion:
    def __init__(self, pg_url: Optional[str] = None):
        self._url = pg_url or PG_URL

    def _conn(self):
        return psycopg.connect(self._url, row_factory=dict_row)

    def crear(self, linea: _LineaEducacion) -> _LineaEducacion:
        with self._conn() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    """INSERT INTO lineas_educacion
                    (linea_id, operacion_id, concepto, cantidad,
                     precio_unitario, tipo_iva)
                    VALUES (%s, %s, %s, %s, %s, %s)
                    ON CONFLICT (linea_id) DO NOTHING""",
                    (linea.linea_id, linea.operacion_id, linea.concepto,
                     linea.cantidad_centimos, linea.precio_unitario_centimos,
                     linea.tipo_iva_centimos),
                )
            conn.commit()
        return linea

    def listar_por_operacion(self, operacion_id: str) -> list[dict]:
        with self._conn() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    "SELECT * FROM lineas_educacion WHERE operacion_id = %s ORDER BY linea_id",
                    (operacion_id,),
                )
                return cur.fetchall()


# ─── Operaciones de Sanidad Privada ───────────────────────────────────────

class RepositorioOperacionSanidadPrivada:
    def __init__(self, pg_url: Optional[str] = None):
        self._url = pg_url or PG_URL

    def _conn(self):
        return psycopg.connect(self._url, row_factory=dict_row)

    def crear(self, operacion: _OperacionSanidadPrivada) -> _OperacionSanidadPrivada:
        with self._conn() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    """INSERT INTO operaciones_sanidad_privada
                    (operacion_id, nombre, subdominio_iae_codigo, tipo_operacion,
                     tercero_id, fecha, importe_base_centimos, tipo_iva_centimos,
                     estado, observaciones, arquetipo_id)
                    VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
                    ON CONFLICT (operacion_id) DO NOTHING""",
                    (operacion.operacion_id, operacion.nombre,
                     operacion.subdominio_iae_codigo, operacion.tipo_operacion,
                     operacion.tercero_id, operacion.fecha,
                     operacion.importe_base_centimos, operacion.tipo_iva_centimos,
                     operacion.estado, operacion.observaciones,
                     operacion.arquetipo_id),
                )
            conn.commit()
        return operacion

    def obtener(self, operacion_id: str) -> Optional[dict]:
        with self._conn() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    "SELECT * FROM operaciones_sanidad_privada WHERE operacion_id = %s",
                    (operacion_id,),
                )
                return cur.fetchone()

    def listar(self, estado: str | None = None) -> list[dict]:
        with self._conn() as conn:
            with conn.cursor() as cur:
                if estado is None:
                    cur.execute("SELECT * FROM operaciones_sanidad_privada ORDER BY fecha DESC")
                else:
                    cur.execute(
                        "SELECT * FROM operaciones_sanidad_privada WHERE estado = %s ORDER BY fecha DESC",
                        (estado,),
                    )
                return cur.fetchall()


class RepositorioLineaSanidadPrivada:
    def __init__(self, pg_url: Optional[str] = None):
        self._url = pg_url or PG_URL

    def _conn(self):
        return psycopg.connect(self._url, row_factory=dict_row)

    def crear(self, linea: _LineaSanidadPrivada) -> _LineaSanidadPrivada:
        with self._conn() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    """INSERT INTO lineas_sanidad_privada
                    (linea_id, operacion_id, concepto, cantidad,
                     precio_unitario, tipo_iva)
                    VALUES (%s, %s, %s, %s, %s, %s)
                    ON CONFLICT (linea_id) DO NOTHING""",
                    (linea.linea_id, linea.operacion_id, linea.concepto,
                     linea.cantidad_centimos, linea.precio_unitario_centimos,
                     linea.tipo_iva_centimos),
                )
            conn.commit()
        return linea

    def listar_por_operacion(self, operacion_id: str) -> list[dict]:
        with self._conn() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    "SELECT * FROM lineas_sanidad_privada WHERE operacion_id = %s ORDER BY linea_id",
                    (operacion_id,),
                )
                return cur.fetchall()


# ─── Operaciones de Inmobiliario ──────────────────────────────────────────

class RepositorioOperacionInmobiliario:
    def __init__(self, pg_url: Optional[str] = None):
        self._url = pg_url or PG_URL

    def _conn(self):
        return psycopg.connect(self._url, row_factory=dict_row)

    def crear(self, operacion: _OperacionInmobiliario) -> _OperacionInmobiliario:
        with self._conn() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    """INSERT INTO operaciones_inmobiliario
                    (operacion_id, nombre, subdominio_iae_codigo, tipo_operacion,
                     tercero_id, fecha, importe_base_centimos, tipo_iva_centimos,
                     estado, observaciones, arquetipo_id)
                    VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
                    ON CONFLICT (operacion_id) DO NOTHING""",
                    (operacion.operacion_id, operacion.nombre,
                     operacion.subdominio_iae_codigo, operacion.tipo_operacion,
                     operacion.tercero_id, operacion.fecha,
                     operacion.importe_base_centimos, operacion.tipo_iva_centimos,
                     operacion.estado, operacion.observaciones,
                     operacion.arquetipo_id),
                )
            conn.commit()
        return operacion

    def obtener(self, operacion_id: str) -> Optional[dict]:
        with self._conn() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    "SELECT * FROM operaciones_inmobiliario WHERE operacion_id = %s",
                    (operacion_id,),
                )
                return cur.fetchone()

    def listar(self, estado: str | None = None) -> list[dict]:
        with self._conn() as conn:
            with conn.cursor() as cur:
                if estado is None:
                    cur.execute("SELECT * FROM operaciones_inmobiliario ORDER BY fecha DESC")
                else:
                    cur.execute(
                        "SELECT * FROM operaciones_inmobiliario WHERE estado = %s ORDER BY fecha DESC",
                        (estado,),
                    )
                return cur.fetchall()


class RepositorioLineaInmobiliario:
    def __init__(self, pg_url: Optional[str] = None):
        self._url = pg_url or PG_URL

    def _conn(self):
        return psycopg.connect(self._url, row_factory=dict_row)

    def crear(self, linea: _LineaInmobiliario) -> _LineaInmobiliario:
        with self._conn() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    """INSERT INTO lineas_inmobiliario
                    (linea_id, operacion_id, concepto, cantidad,
                     precio_unitario, tipo_iva)
                    VALUES (%s, %s, %s, %s, %s, %s)
                    ON CONFLICT (linea_id) DO NOTHING""",
                    (linea.linea_id, linea.operacion_id, linea.concepto,
                     linea.cantidad_centimos, linea.precio_unitario_centimos,
                     linea.tipo_iva_centimos),
                )
            conn.commit()
        return linea

    def listar_por_operacion(self, operacion_id: str) -> list[dict]:
        with self._conn() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    "SELECT * FROM lineas_inmobiliario WHERE operacion_id = %s ORDER BY linea_id",
                    (operacion_id,),
                )
                return cur.fetchall()


# ─── Operaciones de Hostelería ────────────────────────────────────────────

class RepositorioOperacionHosteleria:
    def __init__(self, pg_url: Optional[str] = None):
        self._url = pg_url or PG_URL

    def _conn(self):
        return psycopg.connect(self._url, row_factory=dict_row)

    def crear(self, operacion: _OperacionHosteleria) -> _OperacionHosteleria:
        with self._conn() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    """INSERT INTO operaciones_hosteleria
                    (operacion_id, nombre, subdominio_iae_codigo, tipo_operacion,
                     tercero_id, fecha, importe_base_centimos, tipo_iva_centimos,
                     estado, observaciones, arquetipo_id)
                    VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
                    ON CONFLICT (operacion_id) DO NOTHING""",
                    (operacion.operacion_id, operacion.nombre,
                     operacion.subdominio_iae_codigo, operacion.tipo_operacion,
                     operacion.tercero_id, operacion.fecha,
                     operacion.importe_base_centimos, operacion.tipo_iva_centimos,
                     operacion.estado, operacion.observaciones,
                     operacion.arquetipo_id),
                )
            conn.commit()
        return operacion

    def obtener(self, operacion_id: str) -> Optional[dict]:
        with self._conn() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    "SELECT * FROM operaciones_hosteleria WHERE operacion_id = %s",
                    (operacion_id,),
                )
                return cur.fetchone()

    def listar(self, estado: str | None = None) -> list[dict]:
        with self._conn() as conn:
            with conn.cursor() as cur:
                if estado is None:
                    cur.execute("SELECT * FROM operaciones_hosteleria ORDER BY fecha DESC")
                else:
                    cur.execute(
                        "SELECT * FROM operaciones_hosteleria WHERE estado = %s ORDER BY fecha DESC",
                        (estado,),
                    )
                return cur.fetchall()


class RepositorioLineaHosteleria:
    def __init__(self, pg_url: Optional[str] = None):
        self._url = pg_url or PG_URL

    def _conn(self):
        return psycopg.connect(self._url, row_factory=dict_row)

    def crear(self, linea: _LineaHosteleria) -> _LineaHosteleria:
        with self._conn() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    """INSERT INTO lineas_hosteleria
                    (linea_id, operacion_id, concepto, cantidad,
                     precio_unitario, tipo_iva)
                    VALUES (%s, %s, %s, %s, %s, %s)
                    ON CONFLICT (linea_id) DO NOTHING""",
                    (linea.linea_id, linea.operacion_id, linea.concepto,
                     linea.cantidad_centimos, linea.precio_unitario_centimos,
                     linea.tipo_iva_centimos),
                )
            conn.commit()
        return linea

    def listar_por_operacion(self, operacion_id: str) -> list[dict]:
        with self._conn() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    "SELECT * FROM lineas_hosteleria WHERE operacion_id = %s ORDER BY linea_id",
                    (operacion_id,),
                )
                return cur.fetchall()


# ─── Operaciones de Logística ─────────────────────────────────────────────

class RepositorioOperacionLogistica:
    def __init__(self, pg_url: Optional[str] = None):
        self._url = pg_url or PG_URL

    def _conn(self):
        return psycopg.connect(self._url, row_factory=dict_row)

    def crear(self, operacion: _OperacionLogistica) -> _OperacionLogistica:
        with self._conn() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    """INSERT INTO operaciones_logistica
                    (operacion_id, nombre, subdominio_iae_codigo, tipo_operacion,
                     tercero_id, fecha, importe_base_centimos, tipo_iva_centimos,
                     estado, observaciones, arquetipo_id)
                    VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
                    ON CONFLICT (operacion_id) DO NOTHING""",
                    (operacion.operacion_id, operacion.nombre,
                     operacion.subdominio_iae_codigo, operacion.tipo_operacion,
                     operacion.tercero_id, operacion.fecha,
                     operacion.importe_base_centimos, operacion.tipo_iva_centimos,
                     operacion.estado, operacion.observaciones,
                     operacion.arquetipo_id),
                )
            conn.commit()
        return operacion

    def obtener(self, operacion_id: str) -> Optional[dict]:
        with self._conn() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    "SELECT * FROM operaciones_logistica WHERE operacion_id = %s",
                    (operacion_id,),
                )
                return cur.fetchone()

    def listar(self, estado: str | None = None) -> list[dict]:
        with self._conn() as conn:
            with conn.cursor() as cur:
                if estado is None:
                    cur.execute("SELECT * FROM operaciones_logistica ORDER BY fecha DESC")
                else:
                    cur.execute(
                        "SELECT * FROM operaciones_logistica WHERE estado = %s ORDER BY fecha DESC",
                        (estado,),
                    )
                return cur.fetchall()


class RepositorioLineaLogistica:
    def __init__(self, pg_url: Optional[str] = None):
        self._url = pg_url or PG_URL

    def _conn(self):
        return psycopg.connect(self._url, row_factory=dict_row)

    def crear(self, linea: _LineaLogistica) -> _LineaLogistica:
        with self._conn() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    """INSERT INTO lineas_logistica
                    (linea_id, operacion_id, concepto, cantidad,
                     precio_unitario, tipo_iva)
                    VALUES (%s, %s, %s, %s, %s, %s)
                    ON CONFLICT (linea_id) DO NOTHING""",
                    (linea.linea_id, linea.operacion_id, linea.concepto,
                     linea.cantidad_centimos, linea.precio_unitario_centimos,
                     linea.tipo_iva_centimos),
                )
            conn.commit()
        return linea

    def listar_por_operacion(self, operacion_id: str) -> list[dict]:
        with self._conn() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    "SELECT * FROM lineas_logistica WHERE operacion_id = %s ORDER BY linea_id",
                    (operacion_id,),
                )
                return cur.fetchall()


# ─── Operaciones de Energía Renovable ─────────────────────────────────────

class RepositorioOperacionEnergiaRenovable:
    def __init__(self, pg_url: Optional[str] = None):
        self._url = pg_url or PG_URL

    def _conn(self):
        return psycopg.connect(self._url, row_factory=dict_row)

    def crear(self, operacion: _OperacionEnergiaRenovable) -> _OperacionEnergiaRenovable:
        with self._conn() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    """INSERT INTO operaciones_energia_renovable
                    (operacion_id, nombre, subdominio_iae_codigo, tipo_operacion,
                     tercero_id, fecha, importe_base_centimos, tipo_iva_centimos,
                     estado, observaciones, arquetipo_id)
                    VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
                    ON CONFLICT (operacion_id) DO NOTHING""",
                    (operacion.operacion_id, operacion.nombre,
                     operacion.subdominio_iae_codigo, operacion.tipo_operacion,
                     operacion.tercero_id, operacion.fecha,
                     operacion.importe_base_centimos, operacion.tipo_iva_centimos,
                     operacion.estado, operacion.observaciones,
                     operacion.arquetipo_id),
                )
            conn.commit()
        return operacion

    def obtener(self, operacion_id: str) -> Optional[dict]:
        with self._conn() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    "SELECT * FROM operaciones_energia_renovable WHERE operacion_id = %s",
                    (operacion_id,),
                )
                return cur.fetchone()

    def listar(self, estado: str | None = None) -> list[dict]:
        with self._conn() as conn:
            with conn.cursor() as cur:
                if estado is None:
                    cur.execute("SELECT * FROM operaciones_energia_renovable ORDER BY fecha DESC")
                else:
                    cur.execute(
                        "SELECT * FROM operaciones_energia_renovable WHERE estado = %s ORDER BY fecha DESC",
                        (estado,),
                    )
                return cur.fetchall()


class RepositorioLineaEnergiaRenovable:
    def __init__(self, pg_url: Optional[str] = None):
        self._url = pg_url or PG_URL

    def _conn(self):
        return psycopg.connect(self._url, row_factory=dict_row)

    def crear(self, linea: _LineaEnergiaRenovable) -> _LineaEnergiaRenovable:
        with self._conn() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    """INSERT INTO lineas_energia_renovable
                    (linea_id, operacion_id, concepto, cantidad,
                     precio_unitario, tipo_iva)
                    VALUES (%s, %s, %s, %s, %s, %s)
                    ON CONFLICT (linea_id) DO NOTHING""",
                    (linea.linea_id, linea.operacion_id, linea.concepto,
                     linea.cantidad_centimos, linea.precio_unitario_centimos,
                     linea.tipo_iva_centimos),
                )
            conn.commit()
        return linea

    def listar_por_operacion(self, operacion_id: str) -> list[dict]:
        with self._conn() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    "SELECT * FROM lineas_energia_renovable WHERE operacion_id = %s ORDER BY linea_id",
                    (operacion_id,),
                )
                return cur.fetchall()


# ─── Operaciones de Tecnología SaaS ───────────────────────────────────────

class RepositorioOperacionTecnologiaSaaS:
    def __init__(self, pg_url: Optional[str] = None):
        self._url = pg_url or PG_URL

    def _conn(self):
        return psycopg.connect(self._url, row_factory=dict_row)

    def crear(self, operacion: _OperacionTecnologiaSaaS) -> _OperacionTecnologiaSaaS:
        with self._conn() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    """INSERT INTO operaciones_tecnologia_saas
                    (operacion_id, nombre, subdominio_iae_codigo, tipo_operacion,
                     tercero_id, fecha, importe_base_centimos, tipo_iva_centimos,
                     estado, observaciones, arquetipo_id)
                    VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
                    ON CONFLICT (operacion_id) DO NOTHING""",
                    (operacion.operacion_id, operacion.nombre,
                     operacion.subdominio_iae_codigo, operacion.tipo_operacion,
                     operacion.tercero_id, operacion.fecha,
                     operacion.importe_base_centimos, operacion.tipo_iva_centimos,
                     operacion.estado, operacion.observaciones,
                     operacion.arquetipo_id),
                )
            conn.commit()
        return operacion

    def obtener(self, operacion_id: str) -> Optional[dict]:
        with self._conn() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    "SELECT * FROM operaciones_tecnologia_saas WHERE operacion_id = %s",
                    (operacion_id,),
                )
                return cur.fetchone()

    def listar(self, estado: str | None = None) -> list[dict]:
        with self._conn() as conn:
            with conn.cursor() as cur:
                if estado is None:
                    cur.execute("SELECT * FROM operaciones_tecnologia_saas ORDER BY fecha DESC")
                else:
                    cur.execute(
                        "SELECT * FROM operaciones_tecnologia_saas WHERE estado = %s ORDER BY fecha DESC",
                        (estado,),
                    )
                return cur.fetchall()


class RepositorioLineaTecnologiaSaaS:
    def __init__(self, pg_url: Optional[str] = None):
        self._url = pg_url or PG_URL

    def _conn(self):
        return psycopg.connect(self._url, row_factory=dict_row)

    def crear(self, linea: _LineaTecnologiaSaaS) -> _LineaTecnologiaSaaS:
        with self._conn() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    """INSERT INTO lineas_tecnologia_saas
                    (linea_id, operacion_id, concepto, cantidad,
                     precio_unitario, tipo_iva)
                    VALUES (%s, %s, %s, %s, %s, %s)
                    ON CONFLICT (linea_id) DO NOTHING""",
                    (linea.linea_id, linea.operacion_id, linea.concepto,
                     linea.cantidad_centimos, linea.precio_unitario_centimos,
                     linea.tipo_iva_centimos),
                )
            conn.commit()
        return linea

    def listar_por_operacion(self, operacion_id: str) -> list[dict]:
        with self._conn() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    "SELECT * FROM lineas_tecnologia_saas WHERE operacion_id = %s ORDER BY linea_id",
                    (operacion_id,),
                )
                return cur.fetchall()


# ─── Operaciones de Consultoría ───────────────────────────────────────────

class RepositorioOperacionConsultoria:
    def __init__(self, pg_url: Optional[str] = None):
        self._url = pg_url or PG_URL

    def _conn(self):
        return psycopg.connect(self._url, row_factory=dict_row)

    def crear(self, operacion: _OperacionConsultoria) -> _OperacionConsultoria:
        with self._conn() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    """INSERT INTO operaciones_consultoria
                    (operacion_id, nombre, subdominio_iae_codigo, tipo_operacion,
                     tercero_id, fecha, importe_base_centimos, tipo_iva_centimos,
                     estado, observaciones, arquetipo_id)
                    VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
                    ON CONFLICT (operacion_id) DO NOTHING""",
                    (operacion.operacion_id, operacion.nombre,
                     operacion.subdominio_iae_codigo, operacion.tipo_operacion,
                     operacion.tercero_id, operacion.fecha,
                     operacion.importe_base_centimos, operacion.tipo_iva_centimos,
                     operacion.estado, operacion.observaciones,
                     operacion.arquetipo_id),
                )
            conn.commit()
        return operacion

    def obtener(self, operacion_id: str) -> Optional[dict]:
        with self._conn() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    "SELECT * FROM operaciones_consultoria WHERE operacion_id = %s",
                    (operacion_id,),
                )
                return cur.fetchone()

    def listar(self, estado: str | None = None) -> list[dict]:
        with self._conn() as conn:
            with conn.cursor() as cur:
                if estado is None:
                    cur.execute("SELECT * FROM operaciones_consultoria ORDER BY fecha DESC")
                else:
                    cur.execute(
                        "SELECT * FROM operaciones_consultoria WHERE estado = %s ORDER BY fecha DESC",
                        (estado,),
                    )
                return cur.fetchall()


class RepositorioLineaConsultoria:
    def __init__(self, pg_url: Optional[str] = None):
        self._url = pg_url or PG_URL

    def _conn(self):
        return psycopg.connect(self._url, row_factory=dict_row)

    def crear(self, linea: _LineaConsultoria) -> _LineaConsultoria:
        with self._conn() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    """INSERT INTO lineas_consultoria
                    (linea_id, operacion_id, concepto, cantidad,
                     precio_unitario, tipo_iva)
                    VALUES (%s, %s, %s, %s, %s, %s)
                    ON CONFLICT (linea_id) DO NOTHING""",
                    (linea.linea_id, linea.operacion_id, linea.concepto,
                     linea.cantidad_centimos, linea.precio_unitario_centimos,
                     linea.tipo_iva_centimos),
                )
            conn.commit()
        return linea

    def listar_por_operacion(self, operacion_id: str) -> list[dict]:
        with self._conn() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    "SELECT * FROM lineas_consultoria WHERE operacion_id = %s ORDER BY linea_id",
                    (operacion_id,),
                )
                return cur.fetchall()


# ─── Operaciones de Turismo ───────────────────────────────────────────────

class RepositorioOperacionTurismo:
    def __init__(self, pg_url: Optional[str] = None):
        self._url = pg_url or PG_URL

    def _conn(self):
        return psycopg.connect(self._url, row_factory=dict_row)

    def crear(self, operacion: _OperacionTurismo) -> _OperacionTurismo:
        with self._conn() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    """INSERT INTO operaciones_turismo
                    (operacion_id, nombre, subdominio_iae_codigo, tipo_operacion,
                     tercero_id, fecha, importe_base_centimos, tipo_iva_centimos,
                     estado, observaciones, arquetipo_id)
                    VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
                    ON CONFLICT (operacion_id) DO NOTHING""",
                    (operacion.operacion_id, operacion.nombre,
                     operacion.subdominio_iae_codigo, operacion.tipo_operacion,
                     operacion.tercero_id, operacion.fecha,
                     operacion.importe_base_centimos, operacion.tipo_iva_centimos,
                     operacion.estado, operacion.observaciones,
                     operacion.arquetipo_id),
                )
            conn.commit()
        return operacion

    def obtener(self, operacion_id: str) -> Optional[dict]:
        with self._conn() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    "SELECT * FROM operaciones_turismo WHERE operacion_id = %s",
                    (operacion_id,),
                )
                return cur.fetchone()

    def listar(self, estado: str | None = None) -> list[dict]:
        with self._conn() as conn:
            with conn.cursor() as cur:
                if estado is None:
                    cur.execute("SELECT * FROM operaciones_turismo ORDER BY fecha DESC")
                else:
                    cur.execute(
                        "SELECT * FROM operaciones_turismo WHERE estado = %s ORDER BY fecha DESC",
                        (estado,),
                    )
                return cur.fetchall()


class RepositorioLineaTurismo:
    def __init__(self, pg_url: Optional[str] = None):
        self._url = pg_url or PG_URL

    def _conn(self):
        return psycopg.connect(self._url, row_factory=dict_row)

    def crear(self, linea: _LineaTurismo) -> _LineaTurismo:
        with self._conn() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    """INSERT INTO lineas_turismo
                    (linea_id, operacion_id, concepto, cantidad,
                     precio_unitario, tipo_iva)
                    VALUES (%s, %s, %s, %s, %s, %s)
                    ON CONFLICT (linea_id) DO NOTHING""",
                    (linea.linea_id, linea.operacion_id, linea.concepto,
                     linea.cantidad_centimos, linea.precio_unitario_centimos,
                     linea.tipo_iva_centimos),
                )
            conn.commit()
        return linea

    def listar_por_operacion(self, operacion_id: str) -> list[dict]:
        with self._conn() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    "SELECT * FROM lineas_turismo WHERE operacion_id = %s ORDER BY linea_id",
                    (operacion_id,),
                )
                return cur.fetchall()


# ─── Proyecto ──────────────────────────────────────────────────────────────

class RepositorioTipoProyecto:
    def __init__(self, pg_url: Optional[str] = None):
        self._url = pg_url or PG_URL

    def _conn(self):
        return psycopg.connect(self._url, row_factory=dict_row)

    def crear(self, tipo: _TipoProyecto) -> _TipoProyecto:
        with self._conn() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    """INSERT INTO tipos_proyecto
                    (tipo_proyecto_id, descripcion, orden, activo)
                    VALUES (%s, %s, %s, %s)
                    ON CONFLICT (tipo_proyecto_id) DO NOTHING""",
                    (tipo.tipo_proyecto_id, tipo.descripcion, tipo.orden, tipo.activo),
                )
            conn.commit()
        return tipo

    def obtener(self, tipo_proyecto_id: str) -> Optional[dict]:
        with self._conn() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    "SELECT * FROM tipos_proyecto WHERE tipo_proyecto_id = %s",
                    (tipo_proyecto_id,),
                )
                return cur.fetchone()


class RepositorioProyecto:
    def __init__(self, pg_url: Optional[str] = None):
        self._url = pg_url or PG_URL

    def _conn(self):
        return psycopg.connect(self._url, row_factory=dict_row)

    def crear(self, proyecto: _Proyecto) -> _Proyecto:
        with self._conn() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    """INSERT INTO proyectos
                    (proyecto_id, nombre, tipo_proyecto_id, cliente_id,
                     fecha_inicio, fecha_fin_prevista, fecha_fin_real,
                     costes_indirectos, gastos_generales, beneficio_industrial,
                     iva, estado, observaciones)
                    VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
                    ON CONFLICT (proyecto_id) DO NOTHING""",
                    (
                        proyecto.proyecto_id, proyecto.nombre,
                        proyecto.tipo_proyecto_id, proyecto.cliente_id,
                        proyecto.fecha_inicio, proyecto.fecha_fin_prevista,
                        proyecto.fecha_fin_real, proyecto.costes_indirectos,
                        proyecto.gastos_generales, proyecto.beneficio_industrial,
                        proyecto.iva, proyecto.estado, proyecto.observaciones,
                    ),
                )
            conn.commit()
        return proyecto

    def obtener(self, proyecto_id: str) -> Optional[dict]:
        with self._conn() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    "SELECT * FROM proyectos WHERE proyecto_id = %s",
                    (proyecto_id,),
                )
                return cur.fetchone()


class RepositorioProyectoVersion:
    def __init__(self, pg_url: Optional[str] = None):
        self._url = pg_url or PG_URL

    def _conn(self):
        return psycopg.connect(self._url, row_factory=dict_row)

    def crear(self, version: _ProyectoVersion) -> _ProyectoVersion:
        with self._conn() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    """INSERT INTO proyectos_version
                    (version_id, proyecto_id, tipo_version_id, descripcion_corta,
                     descripcion_larga, fecha_proyecto, ambito_estudio, afecta_a, activo)
                    VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
                    ON CONFLICT (version_id) DO NOTHING""",
                    (
                        version.version_id, version.proyecto_id,
                        version.tipo_version_id, version.descripcion_corta,
                        version.descripcion_larga, version.fecha_proyecto,
                        version.ambito_estudio, version.afecta_a, version.activo,
                    ),
                )
            conn.commit()
        return version

    def obtener(self, version_id: str) -> Optional[dict]:
        with self._conn() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    "SELECT * FROM proyectos_version WHERE version_id = %s",
                    (version_id,),
                )
                return cur.fetchone()


class RepositorioProyectoObra:
    def __init__(self, pg_url: Optional[str] = None):
        self._url = pg_url or PG_URL

    def _conn(self):
        return psycopg.connect(self._url, row_factory=dict_row)

    def crear(self, enlace: _ProyectoObra) -> _ProyectoObra:
        with self._conn() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    """INSERT INTO proyectos_obra
                    (proyecto_id, obra_id, orden, activo)
                    VALUES (%s, %s, %s, %s)
                    ON CONFLICT (proyecto_id, obra_id) DO NOTHING""",
                    (enlace.proyecto_id, enlace.obra_id, enlace.orden, enlace.activo),
                )
            conn.commit()
        return enlace

    def listar_obras_por_proyecto(self, proyecto_id: str) -> list[dict]:
        with self._conn() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    "SELECT * FROM proyectos_obra WHERE proyecto_id = %s ORDER BY orden",
                    (proyecto_id,),
                )
                return cur.fetchall()


# ─── Organización ──────────────────────────────────────────────────────────

class RepositorioGrupo:
    def __init__(self, pg_url: Optional[str] = None):
        self._url = pg_url or PG_URL

    def _conn(self):
        return psycopg.connect(self._url, row_factory=dict_row)

    def crear(self, grupo: _Grupo) -> _Grupo:
        with self._conn() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    """INSERT INTO org_grupos
                    (grupo_id, nombre, composicion, activo)
                    VALUES (%s, %s, %s, %s)
                    ON CONFLICT (grupo_id) DO NOTHING""",
                    (grupo.grupo_id, grupo.nombre, grupo.composicion, grupo.activo),
                )
            conn.commit()
        return grupo

    def obtener(self, grupo_id: str) -> Optional[dict]:
        with self._conn() as conn:
            with conn.cursor() as cur:
                cur.execute("SELECT * FROM org_grupos WHERE grupo_id = %s", (grupo_id,))
                return cur.fetchone()


class RepositorioCentral:
    def __init__(self, pg_url: Optional[str] = None):
        self._url = pg_url or PG_URL

    def _conn(self):
        return psycopg.connect(self._url, row_factory=dict_row)

    def crear(self, central: _Central) -> _Central:
        with self._conn() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    """INSERT INTO org_centrals
                    (central_id, grupo_id, nombre, id_dom_emp, activo)
                    VALUES (%s, %s, %s, %s, %s)
                    ON CONFLICT (central_id) DO NOTHING""",
                    (central.central_id, central.grupo_id, central.nombre,
                     central.id_dom_emp, central.activo),
                )
            conn.commit()
        return central

    def obtener(self, central_id: str) -> Optional[dict]:
        with self._conn() as conn:
            with conn.cursor() as cur:
                cur.execute("SELECT * FROM org_centrals WHERE central_id = %s", (central_id,))
                return cur.fetchone()


class RepositorioDepartamento:
    def __init__(self, pg_url: Optional[str] = None):
        self._url = pg_url or PG_URL

    def _conn(self):
        return psycopg.connect(self._url, row_factory=dict_row)

    def crear(self, depto: _Departamento) -> _Departamento:
        with self._conn() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    """INSERT INTO org_departamentos
                    (departamento_id, central_id, nombre, orden, activo)
                    VALUES (%s, %s, %s, %s, %s)
                    ON CONFLICT (departamento_id) DO NOTHING""",
                    (depto.departamento_id, depto.central_id, depto.nombre,
                     depto.orden, depto.activo),
                )
            conn.commit()
        return depto

    def obtener(self, departamento_id: str) -> Optional[dict]:
        with self._conn() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    "SELECT * FROM org_departamentos WHERE departamento_id = %s",
                    (departamento_id,),
                )
                return cur.fetchone()


class RepositorioDivision:
    def __init__(self, pg_url: Optional[str] = None):
        self._url = pg_url or PG_URL

    def _conn(self):
        return psycopg.connect(self._url, row_factory=dict_row)

    def crear(self, div: _Division) -> _Division:
        with self._conn() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    """INSERT INTO org_divisiones
                    (division_id, departamento_id, nombre, activo)
                    VALUES (%s, %s, %s, %s)
                    ON CONFLICT (division_id) DO NOTHING""",
                    (div.division_id, div.departamento_id, div.nombre, div.activo),
                )
            conn.commit()
        return div

    def obtener(self, division_id: str) -> Optional[dict]:
        with self._conn() as conn:
            with conn.cursor() as cur:
                cur.execute("SELECT * FROM org_divisiones WHERE division_id = %s", (division_id,))
                return cur.fetchone()


class RepositorioArea:
    def __init__(self, pg_url: Optional[str] = None):
        self._url = pg_url or PG_URL

    def _conn(self):
        return psycopg.connect(self._url, row_factory=dict_row)

    def crear(self, area: _Area) -> _Area:
        with self._conn() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    """INSERT INTO org_areas
                    (area_id, division_id, nombre, activo)
                    VALUES (%s, %s, %s, %s)
                    ON CONFLICT (area_id) DO NOTHING""",
                    (area.area_id, area.division_id, area.nombre, area.activo),
                )
            conn.commit()
        return area

    def obtener(self, area_id: str) -> Optional[dict]:
        with self._conn() as conn:
            with conn.cursor() as cur:
                cur.execute("SELECT * FROM org_areas WHERE area_id = %s", (area_id,))
                return cur.fetchone()


class RepositorioDelegacion:
    def __init__(self, pg_url: Optional[str] = None):
        self._url = pg_url or PG_URL

    def _conn(self):
        return psycopg.connect(self._url, row_factory=dict_row)

    def crear(self, delegacion: _Delegacion) -> _Delegacion:
        with self._conn() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    """INSERT INTO org_delegaciones
                    (delegacion_id, departamento_id, id_dom_per_jur, nombre, activo)
                    VALUES (%s, %s, %s, %s, %s)
                    ON CONFLICT (delegacion_id) DO NOTHING""",
                    (delegacion.delegacion_id, delegacion.departamento_id,
                     delegacion.id_dom_per_jur, delegacion.nombre, delegacion.activo),
                )
            conn.commit()
        return delegacion

    def obtener(self, delegacion_id: str) -> Optional[dict]:
        with self._conn() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    "SELECT * FROM org_delegaciones WHERE delegacion_id = %s",
                    (delegacion_id,),
                )
                return cur.fetchone()


class RepositorioGrupoObra:
    def __init__(self, pg_url: Optional[str] = None):
        self._url = pg_url or PG_URL

    def _conn(self):
        return psycopg.connect(self._url, row_factory=dict_row)

    def crear(self, grupo_obra: _GrupoObra) -> _GrupoObra:
        with self._conn() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    """INSERT INTO org_grupos_obra
                    (grupo_obra_id, delegacion_id, nombre, activo)
                    VALUES (%s, %s, %s, %s)
                    ON CONFLICT (grupo_obra_id) DO NOTHING""",
                    (grupo_obra.grupo_obra_id, grupo_obra.delegacion_id,
                     grupo_obra.nombre, grupo_obra.activo),
                )
            conn.commit()
        return grupo_obra

    def obtener(self, grupo_obra_id: str) -> Optional[dict]:
        with self._conn() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    "SELECT * FROM org_grupos_obra WHERE grupo_obra_id = %s",
                    (grupo_obra_id,),
                )
                return cur.fetchone()


class RepositorioPuestoTrabajo:
    def __init__(self, pg_url: Optional[str] = None):
        self._url = pg_url or PG_URL

    def _conn(self):
        return psycopg.connect(self._url, row_factory=dict_row)

    def crear(self, puesto: _PuestoTrabajo) -> _PuestoTrabajo:
        with self._conn() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    """INSERT INTO org_puestos_trabajo
                    (puesto_trabajo_id, id_dom_per_jur, id_fil_per_fis, cargo,
                     telefono_directo, fax_particular, telefono_movil, activo)
                    VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
                    ON CONFLICT (puesto_trabajo_id) DO NOTHING""",
                    (
                        puesto.puesto_trabajo_id, puesto.id_dom_per_jur,
                        puesto.id_fil_per_fis, puesto.cargo,
                        puesto.telefono_directo, puesto.fax_particular,
                        puesto.telefono_movil, puesto.activo,
                    ),
                )
            conn.commit()
        return puesto

    def obtener(self, puesto_trabajo_id: str) -> Optional[dict]:
        with self._conn() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    "SELECT * FROM org_puestos_trabajo WHERE puesto_trabajo_id = %s",
                    (puesto_trabajo_id,),
                )
                return cur.fetchone()


class RepositorioObraOrganizacion:
    def __init__(self, pg_url: Optional[str] = None):
        self._url = pg_url or PG_URL

    def _conn(self):
        return psycopg.connect(self._url, row_factory=dict_row)

    def crear(self, enlace: _ObraOrganizacion) -> _ObraOrganizacion:
        with self._conn() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    """INSERT INTO org_obra_organizacion
                    (obra_organizacion_id, obra_id, area_id, grupo_obra_id)
                    VALUES (%s, %s, %s, %s)
                    ON CONFLICT (obra_organizacion_id) DO NOTHING""",
                    (
                        enlace.obra_organizacion_id, enlace.obra_id,
                        enlace.area_id, enlace.grupo_obra_id,
                    ),
                )
            conn.commit()
        return enlace

    def obtener(self, obra_organizacion_id: str) -> Optional[dict]:
        with self._conn() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    "SELECT * FROM org_obra_organizacion WHERE obra_organizacion_id = %s",
                    (obra_organizacion_id,),
                )
                return cur.fetchone()


# ─── Clasificación jerárquica 8 niveles ────────────────────────────────────

class RepositorioNivel0:
    def __init__(self, pg_url: Optional[str] = None):
        self._url = pg_url or PG_URL

    def _conn(self):
        return psycopg.connect(self._url, row_factory=dict_row)

    def crear(self, nivel: _Nivel0) -> _Nivel0:
        with self._conn() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    """INSERT INTO clasificacion_nivel0
                    (id_reg, descripcion, clase, activo)
                    VALUES (%s, %s, %s, %s)
                    ON CONFLICT (id_reg) DO NOTHING""",
                    (nivel.id_reg, nivel.descripcion, nivel.clase, nivel.activo),
                )
            conn.commit()
        return nivel

    def obtener(self, id_reg: int) -> Optional[dict]:
        with self._conn() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    "SELECT * FROM clasificacion_nivel0 WHERE id_reg = %s",
                    (id_reg,),
                )
                return cur.fetchone()


class RepositorioNivel1:
    def __init__(self, pg_url: Optional[str] = None):
        self._url = pg_url or PG_URL

    def _conn(self):
        return psycopg.connect(self._url, row_factory=dict_row)

    def crear(self, nivel: _Nivel1) -> _Nivel1:
        with self._conn() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    """INSERT INTO clasificacion_nivel1
                    (id_reg, id_reg_n0, descripcion, clase, activo)
                    VALUES (%s, %s, %s, %s, %s)
                    ON CONFLICT (id_reg) DO NOTHING""",
                    (nivel.id_reg, nivel.id_reg_n0, nivel.descripcion,
                     nivel.clase, nivel.activo),
                )
            conn.commit()
        return nivel

    def obtener(self, id_reg: int) -> Optional[dict]:
        with self._conn() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    "SELECT * FROM clasificacion_nivel1 WHERE id_reg = %s",
                    (id_reg,),
                )
                return cur.fetchone()


class RepositorioNivel2:
    def __init__(self, pg_url: Optional[str] = None):
        self._url = pg_url or PG_URL

    def _conn(self):
        return psycopg.connect(self._url, row_factory=dict_row)

    def crear(self, nivel: _Nivel2) -> _Nivel2:
        with self._conn() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    """INSERT INTO clasificacion_nivel2
                    (id_reg, id_reg_n1, descripcion, clase, activo)
                    VALUES (%s, %s, %s, %s, %s)
                    ON CONFLICT (id_reg) DO NOTHING""",
                    (nivel.id_reg, nivel.id_reg_n1, nivel.descripcion,
                     nivel.clase, nivel.activo),
                )
            conn.commit()
        return nivel

    def obtener(self, id_reg: int) -> Optional[dict]:
        with self._conn() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    "SELECT * FROM clasificacion_nivel2 WHERE id_reg = %s",
                    (id_reg,),
                )
                return cur.fetchone()


class RepositorioNivel3:
    def __init__(self, pg_url: Optional[str] = None):
        self._url = pg_url or PG_URL

    def _conn(self):
        return psycopg.connect(self._url, row_factory=dict_row)

    def crear(self, nivel: _Nivel3) -> _Nivel3:
        with self._conn() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    """INSERT INTO clasificacion_nivel3
                    (id_reg, id_reg_n2, descripcion, clase, activo)
                    VALUES (%s, %s, %s, %s, %s)
                    ON CONFLICT (id_reg) DO NOTHING""",
                    (nivel.id_reg, nivel.id_reg_n2, nivel.descripcion,
                     nivel.clase, nivel.activo),
                )
            conn.commit()
        return nivel

    def obtener(self, id_reg: int) -> Optional[dict]:
        with self._conn() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    "SELECT * FROM clasificacion_nivel3 WHERE id_reg = %s",
                    (id_reg,),
                )
                return cur.fetchone()


class RepositorioNivel4:
    def __init__(self, pg_url: Optional[str] = None):
        self._url = pg_url or PG_URL

    def _conn(self):
        return psycopg.connect(self._url, row_factory=dict_row)

    def crear(self, nivel: _Nivel4) -> _Nivel4:
        with self._conn() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    """INSERT INTO clasificacion_nivel4
                    (id_reg, id_reg_n3, descripcion, clase, activo)
                    VALUES (%s, %s, %s, %s, %s)
                    ON CONFLICT (id_reg) DO NOTHING""",
                    (nivel.id_reg, nivel.id_reg_n3, nivel.descripcion,
                     nivel.clase, nivel.activo),
                )
            conn.commit()
        return nivel

    def obtener(self, id_reg: int) -> Optional[dict]:
        with self._conn() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    "SELECT * FROM clasificacion_nivel4 WHERE id_reg = %s",
                    (id_reg,),
                )
                return cur.fetchone()


class RepositorioNivel5:
    def __init__(self, pg_url: Optional[str] = None):
        self._url = pg_url or PG_URL

    def _conn(self):
        return psycopg.connect(self._url, row_factory=dict_row)

    def crear(self, nivel: _Nivel5) -> _Nivel5:
        with self._conn() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    """INSERT INTO clasificacion_nivel5
                    (id_reg, id_reg_n4, descripcion, clase, activo)
                    VALUES (%s, %s, %s, %s, %s)
                    ON CONFLICT (id_reg) DO NOTHING""",
                    (nivel.id_reg, nivel.id_reg_n4, nivel.descripcion,
                     nivel.clase, nivel.activo),
                )
            conn.commit()
        return nivel

    def obtener(self, id_reg: int) -> Optional[dict]:
        with self._conn() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    "SELECT * FROM clasificacion_nivel5 WHERE id_reg = %s",
                    (id_reg,),
                )
                return cur.fetchone()


class RepositorioNivel6:
    def __init__(self, pg_url: Optional[str] = None):
        self._url = pg_url or PG_URL

    def _conn(self):
        return psycopg.connect(self._url, row_factory=dict_row)

    def crear(self, nivel: _Nivel6) -> _Nivel6:
        with self._conn() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    """INSERT INTO clasificacion_nivel6
                    (id_reg, id_reg_n5, descripcion, clase, activo)
                    VALUES (%s, %s, %s, %s, %s)
                    ON CONFLICT (id_reg) DO NOTHING""",
                    (nivel.id_reg, nivel.id_reg_n5, nivel.descripcion,
                     nivel.clase, nivel.activo),
                )
            conn.commit()
        return nivel

    def obtener(self, id_reg: int) -> Optional[dict]:
        with self._conn() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    "SELECT * FROM clasificacion_nivel6 WHERE id_reg = %s",
                    (id_reg,),
                )
                return cur.fetchone()


class RepositorioNivel7:
    def __init__(self, pg_url: Optional[str] = None):
        self._url = pg_url or PG_URL

    def _conn(self):
        return psycopg.connect(self._url, row_factory=dict_row)

    def crear(self, nivel: _Nivel7) -> _Nivel7:
        with self._conn() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    """INSERT INTO clasificacion_nivel7
                    (id_reg, id_reg_n6, descripcion, clase, activo)
                    VALUES (%s, %s, %s, %s)
                    ON CONFLICT (id_reg) DO NOTHING""",
                    (nivel.id_reg, nivel.id_reg_n6, nivel.descripcion,
                     nivel.clase, nivel.activo),
                )
            conn.commit()
        return nivel

    def obtener(self, id_reg: int) -> Optional[dict]:
        with self._conn() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    "SELECT * FROM clasificacion_nivel7 WHERE id_reg = %s",
                    (id_reg,),
                )
                return cur.fetchone()


class RepositorioClasificacionConcepto:
    def __init__(self, pg_url: Optional[str] = None):
        self._url = pg_url or PG_URL

    def _conn(self):
        return psycopg.connect(self._url, row_factory=dict_row)

    def crear(self, clasificacion: _ClasificacionConcepto) -> _ClasificacionConcepto:
        with self._conn() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    """INSERT INTO clasificacion_concepto
                    (entidad_id, tipo_entidad, id_nivel0, id_nivel1, id_nivel2,
                     id_nivel3, id_nivel4, id_nivel5, id_nivel6, id_nivel7)
                    VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
                    ON CONFLICT (entidad_id, tipo_entidad) DO NOTHING""",
                    (
                        clasificacion.entidad_id, clasificacion.tipo_entidad,
                        clasificacion.id_nivel0, clasificacion.id_nivel1,
                        clasificacion.id_nivel2, clasificacion.id_nivel3,
                        clasificacion.id_nivel4, clasificacion.id_nivel5,
                        clasificacion.id_nivel6, clasificacion.id_nivel7,
                    ),
                )
            conn.commit()
        return clasificacion

    def obtener(self, entidad_id: str, tipo_entidad: str) -> Optional[dict]:
        with self._conn() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    "SELECT * FROM clasificacion_concepto WHERE entidad_id = %s AND tipo_entidad = %s",
                    (entidad_id, tipo_entidad),
                )
                return cur.fetchone()


# ─── Medición parametrizada ────────────────────────────────────────────────

class RepositorioTipoMedicion:
    def __init__(self, pg_url: Optional[str] = None):
        self._url = pg_url or PG_URL

    def _conn(self):
        return psycopg.connect(self._url, row_factory=dict_row)

    def crear(self, tipo: _TipoMedicion) -> _TipoMedicion:
        import json
        with self._conn() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    """INSERT INTO tipos_medicion
                    (tipo_medicion_id, descripcion, tipo_medicion_n1,
                     tipo_medicion_n2, formula, parametros, activo)
                    VALUES (%s, %s, %s, %s, %s, %s, %s)
                    ON CONFLICT (tipo_medicion_id) DO NOTHING""",
                    (
                        tipo.tipo_medicion_id, tipo.descripcion,
                        tipo.tipo_medicion_n1, tipo.tipo_medicion_n2,
                        tipo.formula,
                        json.dumps(tipo.parametros) if tipo.parametros else None,
                        tipo.activo,
                    ),
                )
            conn.commit()
        return tipo

    def obtener(self, tipo_medicion_id: str) -> Optional[dict]:
        with self._conn() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    "SELECT * FROM tipos_medicion WHERE tipo_medicion_id = %s",
                    (tipo_medicion_id,),
                )
                return cur.fetchone()


class RepositorioMedicionParametrizada:
    def __init__(self, pg_url: Optional[str] = None):
        self._url = pg_url or PG_URL

    def _conn(self):
        return psycopg.connect(self._url, row_factory=dict_row)

    def crear(self, medicion: _MedicionParametrizada) -> _MedicionParametrizada:
        with self._conn() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    """INSERT INTO mediciones_parametrizadas
                    (medicion_id, obra_id, partida_id, tipo_medicion_id,
                     fecha_medicion, cantidad_base_centimos,
                     valor_parametro_1, valor_parametro_2, valor_parametro_3,
                     valor_parametro_4, valor_parametro_5, valor_parametro_6,
                     valor_parametro_7, valor_parametro_8, valor_parametro_9,
                     estado, observaciones)
                    VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s,
                            %s, %s, %s, %s, %s)
                    ON CONFLICT (medicion_id) DO NOTHING""",
                    (
                        medicion.medicion_id, medicion.obra_id,
                        medicion.partida_id, medicion.tipo_medicion_id,
                        medicion.fecha_medicion, medicion.cantidad_base_centimos,
                        medicion.valor_parametro_1, medicion.valor_parametro_2,
                        medicion.valor_parametro_3, medicion.valor_parametro_4,
                        medicion.valor_parametro_5, medicion.valor_parametro_6,
                        medicion.valor_parametro_7, medicion.valor_parametro_8,
                        medicion.valor_parametro_9, medicion.estado,
                        medicion.observaciones,
                    ),
                )
            conn.commit()
        return medicion

    def obtener(self, medicion_id: str) -> Optional[dict]:
        with self._conn() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    "SELECT * FROM mediciones_parametrizadas WHERE medicion_id = %s",
                    (medicion_id,),
                )
                return cur.fetchone()

    def listar_por_obra(self, obra_id: str) -> list[dict]:
        with self._conn() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    "SELECT * FROM mediciones_parametrizadas WHERE obra_id = %s ORDER BY fecha_medicion",
                    (obra_id,),
                )
                return cur.fetchall()


# ─── Vinculación analítica: asiento → partida → obra → proyecto ────────────

class RepositorioAsientoPartidaObra:
    def __init__(self, pg_url: Optional[str] = None):
        self._url = pg_url or PG_URL

    def _conn(self):
        return psycopg.connect(self._url, row_factory=dict_row)

    def crear(
        self,
        asiento_indice: int,
        empresa_id: str,
        partida_id: str,
        obra_id: str,
        proyecto_id: str | None,
        importe_base_centimos: int,
        importe_iva_centimos: int,
        fecha_contable: date,
    ) -> dict:
        from datetime import date as _date
        if isinstance(fecha_contable, str):
            fecha_contable = _date.fromisoformat(fecha_contable)
        with self._conn() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    """INSERT INTO asiento_partida_obra
                    (asiento_indice, empresa_id, partida_id, obra_id, proyecto_id,
                     importe_base_centimos, importe_iva_centimos, fecha_contable)
                    VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
                    ON CONFLICT (asiento_indice, empresa_id, partida_id, obra_id)
                    DO UPDATE SET
                        proyecto_id = EXCLUDED.proyecto_id,
                        importe_base_centimos = EXCLUDED.importe_base_centimos,
                        importe_iva_centimos = EXCLUDED.importe_iva_centimos,
                        fecha_contable = EXCLUDED.fecha_contable""",
                    (
                        asiento_indice, empresa_id, partida_id, obra_id,
                        proyecto_id, importe_base_centimos, importe_iva_centimos,
                        fecha_contable,
                    ),
                )
            conn.commit()
        return {
            "asiento_indice": asiento_indice,
            "empresa_id": empresa_id,
            "partida_id": partida_id,
            "obra_id": obra_id,
            "proyecto_id": proyecto_id,
        }

    def listar_por_obra(self, obra_id: str) -> list[dict]:
        with self._conn() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    "SELECT * FROM asiento_partida_obra WHERE obra_id = %s ORDER BY fecha_contable",
                    (obra_id,),
                )
                return cur.fetchall()


# ─── Programación CPM ──────────────────────────────────────────────────────

class RepositorioActividadProgramada:
    def __init__(self, pg_url: Optional[str] = None):
        self._url = pg_url or PG_URL

    def _conn(self):
        return psycopg.connect(self._url, row_factory=dict_row)

    def crear(self, actividad: ActividadProgramadaCustodia) -> ActividadProgramadaCustodia:
        with self._conn() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    """INSERT INTO actividad_programada
                    (actividad_id, nombre, tipo_actividad, subdominio_iae_codigo,
                     duracion_horas, duracion_unidad, fecha_inicio_plan,
                     fecha_fin_plan, fecha_inicio_real, fecha_fin_real, estado,
                     prioridad, es_critico, holgura_total, holgura_libre,
                     fecha_inicio_temprano, fecha_fin_temprano,
                     fecha_inicio_tardio, fecha_fin_tardia, observaciones)
                    VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s,
                            %s, %s, %s, %s, %s, %s, %s, %s)
                    ON CONFLICT (actividad_id) DO NOTHING""",
                    (
                        actividad.actividad_id, actividad.nombre,
                        actividad.tipo_actividad, actividad.subdominio_iae_codigo,
                        actividad.duracion_horas, actividad.duracion_unidad,
                        actividad.fecha_inicio_plan, actividad.fecha_fin_plan,
                        actividad.fecha_inicio_real, actividad.fecha_fin_real,
                        actividad.estado, actividad.prioridad,
                        actividad.es_critico, actividad.holgura_total,
                        actividad.holgura_libre,
                        actividad.fecha_inicio_temprano,
                        actividad.fecha_fin_temprano,
                        actividad.fecha_inicio_tardio,
                        actividad.fecha_fin_tardia,
                        actividad.observaciones,
                    ),
                )
            conn.commit()
        return actividad

    def obtener(self, actividad_id: str) -> Optional[dict]:
        with self._conn() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    "SELECT * FROM actividad_programada WHERE actividad_id = %s",
                    (actividad_id,),
                )
                return cur.fetchone()

    def listar(self, estado: str | None = None) -> list[dict]:
        with self._conn() as conn:
            with conn.cursor() as cur:
                if estado is None:
                    cur.execute(
                        "SELECT * FROM actividad_programada ORDER BY nombre"
                    )
                else:
                    cur.execute(
                        "SELECT * FROM actividad_programada WHERE estado = %s ORDER BY nombre",
                        (estado,),
                    )
                return cur.fetchall()

    def actualizar(self, actividad: ActividadProgramadaCustodia) -> ActividadProgramadaCustodia:
        with self._conn() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    """UPDATE actividad_programada SET
                    nombre = %s, tipo_actividad = %s,
                    subdominio_iae_codigo = %s, duracion_horas = %s,
                    duracion_unidad = %s, fecha_inicio_plan = %s,
                    fecha_fin_plan = %s, fecha_inicio_real = %s,
                    fecha_fin_real = %s, estado = %s, prioridad = %s,
                    es_critico = %s, holgura_total = %s, holgura_libre = %s,
                    fecha_inicio_temprano = %s, fecha_fin_temprano = %s,
                    fecha_inicio_tardio = %s, fecha_fin_tardia = %s,
                    observaciones = %s
                    WHERE actividad_id = %s""",
                    (
                        actividad.nombre, actividad.tipo_actividad,
                        actividad.subdominio_iae_codigo, actividad.duracion_horas,
                        actividad.duracion_unidad,
                        actividad.fecha_inicio_plan, actividad.fecha_fin_plan,
                        actividad.fecha_inicio_real, actividad.fecha_fin_real,
                        actividad.estado, actividad.prioridad,
                        actividad.es_critico, actividad.holgura_total,
                        actividad.holgura_libre,
                        actividad.fecha_inicio_temprano,
                        actividad.fecha_fin_temprano,
                        actividad.fecha_inicio_tardio,
                        actividad.fecha_fin_tardia,
                        actividad.observaciones,
                        actividad.actividad_id,
                    ),
                )
            conn.commit()
        return actividad


class RepositorioPrecedenciaActividad:
    def __init__(self, pg_url: Optional[str] = None):
        self._url = pg_url or PG_URL

    def _conn(self):
        return psycopg.connect(self._url, row_factory=dict_row)

    def crear(self, prelacion: PrecedenciaActividadCustodia) -> PrecedenciaActividadCustodia:
        with self._conn() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    """INSERT INTO precedencia_actividad
                    (prelacion_id, actividad_origen_id, actividad_destino_id,
                     tipo_prelacion, retardo_horas, porcentaje_superposicion,
                     obligatoria)
                    VALUES (%s, %s, %s, %s, %s, %s, %s)
                    ON CONFLICT (prelacion_id) DO NOTHING""",
                    (
                        prelacion.prelacion_id,
                        prelacion.actividad_origen_id,
                        prelacion.actividad_destino_id,
                        prelacion.tipo_prelacion,
                        prelacion.retardo_horas,
                        prelacion.porcentaje_superposicion,
                        prelacion.obligatoria,
                    ),
                )
            conn.commit()
        return prelacion

    def obtener(self, prelacion_id: str) -> Optional[dict]:
        with self._conn() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    "SELECT * FROM precedencia_actividad WHERE prelacion_id = %s",
                    (prelacion_id,),
                )
                return cur.fetchone()

    def listar_por_actividad(self, actividad_id: str) -> list[dict]:
        """Devuelve todas las prelaciones donde la actividad es origen o destino."""
        with self._conn() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    """SELECT * FROM precedencia_actividad
                    WHERE actividad_origen_id = %s OR actividad_destino_id = %s
                    ORDER BY actividad_origen_id, actividad_destino_id""",
                    (actividad_id, actividad_id),
                )
                return cur.fetchall()

    def listar_sucesores(self, actividad_id: str) -> list[dict]:
        with self._conn() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    """SELECT * FROM precedencia_actividad
                    WHERE actividad_origen_id = %s ORDER BY actividad_destino_id""",
                    (actividad_id,),
                )
                return cur.fetchall()

    def listar_predecesores(self, actividad_id: str) -> list[dict]:
        with self._conn() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    """SELECT * FROM precedencia_actividad
                    WHERE actividad_destino_id = %s ORDER BY actividad_origen_id""",
                    (actividad_id,),
                )
                return cur.fetchall()

    def eliminar(self, prelacion_id: str) -> bool:
        with self._conn() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    "DELETE FROM precedencia_actividad WHERE prelacion_id = %s",
                    (prelacion_id,),
                )
            conn.commit()
            return cur.rowcount > 0


class RepositorioHito:
    def __init__(self, pg_url: Optional[str] = None):
        self._url = pg_url or PG_URL

    def _conn(self):
        return psycopg.connect(self._url, row_factory=dict_row)

    def crear(self, hito: HitoCustodia) -> HitoCustodia:
        with self._conn() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    """INSERT INTO hito
                    (hito_id, nombre, actividad_id, tipo,
                     fecha_planificada, fecha_real, critico)
                    VALUES (%s, %s, %s, %s, %s, %s, %s)
                    ON CONFLICT (hito_id) DO NOTHING""",
                    (
                        hito.hito_id, hito.nombre, hito.actividad_id,
                        hito.tipo, hito.fecha_planificada, hito.fecha_real,
                        hito.critico,
                    ),
                )
            conn.commit()
        return hito

    def obtener(self, hito_id: str) -> Optional[dict]:
        with self._conn() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    "SELECT * FROM hito WHERE hito_id = %s", (hito_id,),
                )
                return cur.fetchone()

    def listar_por_actividad(self, actividad_id: str) -> list[dict]:
        with self._conn() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    "SELECT * FROM hito WHERE actividad_id = %s ORDER BY fecha_planificada",
                    (actividad_id,),
                )
                return cur.fetchall()

    def listar(self) -> list[dict]:
        with self._conn() as conn:
            with conn.cursor() as cur:
                cur.execute("SELECT * FROM hito ORDER BY fecha_planificada")
                return cur.fetchall()


