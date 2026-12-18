# -*- coding: utf-8 -*-
"""API externa para integración con sistemas de terceros.

Expone los endpoints que otros sistemas (contabilidad externa, gestorías,
bancos, clientes finales) necesitan para consultar y enviar datos a
conta-rizoma4 sin tener que entrar en la aplicación.

Endpoints:
    GET  /api-externo/operaciones              — listar operaciones con filtros
    GET  /api-externo/operaciones/{operacion_id} — detalle de una operación
    GET  /api-externo/asientos/{operacion_id}    — asiento contable de una operación
    POST /api-externo/certificados               — crear certificado y asiento
    GET  /api-externo/estado/{operacion_id}      — estado para webhooks/consulta rápida

Autorización: requiere token Bearer válido (mismo sistema que el resto de la API).
"""

from __future__ import annotations

from datetime import date, datetime
from decimal import Decimal
from typing import Optional
import uuid
import logging

from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel, ConfigDict

from ...dominio.servicios.nucleo import NucleoEpistemicoContable
from ...dominio.servicios.persistencia import PersistenciaContabilidad
from ...infra.schema_registry import schema_registry
from ...infra.tracing import mensaje_con_trazado
from ...dominio.servicios.programacion_rizomatica import (
    registrar_actividad_programada,
    registrar_precedencia,
    registrar_hito,
    actualizar_fecha_real_actividad,
    vincular_certificado_con_actividad,
    cambiar_estado_epistemologico_actividad,
    obtener_estado_actividad,
)
from ...dominio.entidades.programacion import (
    ActividadProgramada,
    PrecedenciaActividad,
    Hito,
    UnidadDuracion,
)
from ...dominio.entidades.contables import Actor, Rol
from ...dominio.entidades.economicas import (
    EntidadContable,
    FechaEconomica,
    HechoEconomico,
    EstadoEpistemologico,
    Magnitud,
)
from ...dominio.iae.arquetipos_construccion import (
    obtener_arquetipo_construccion,
)
from ...config.postgresql import PG_URL
from ...custodia.modelo import OperacionSectorial
from .auth import requerir_usuario, requerir_roles
from ..rizoma4_client import ClienteRizoma4

logger = logging.getLogger(__name__)

# Cliente para notificar a rizoma4 (usado solo como fallback directo;
# el camino normal es vía outbox + worker publicador).
_client_rizoma4 = ClienteRizoma4()


def _guardar_evento_outbox_asiento(
    persistencia: PersistenciaContabilidad,
    *,
    agregado_tipo: str,
    agregado_id: str,
    evento_tipo: str,
    operacion_id: str,
    hecho_id: str,
    empresa_id: str,
    fecha_contable: str,
    debe_total_centimos: int,
    haber_total_centimos: int,
    asiento_cuadrado: bool,
    linea_cuentas: list[str],
    subdominio_iae: str | None = None,
    tipo_operacion: str | None = None,
    cur=None,
) -> None:
    """Guarda un evento de asiento en el outbox de sincronización.

    Se escribe en la misma unidad de trabajo que el asiento contable.
    Un worker publicador (scripts/worker_publicador_outbox.py) se encarga
    de reenviar los eventos no procesados al bus de mensajes / rizoma4.
    """
    idempotency_key = f"{agregado_tipo}:{agregado_id}:{evento_tipo}"
    payload = {
        "schema_version": 1,
        "operacion_id": operacion_id,
        "hecho_id": hecho_id,
        "empresa_id": empresa_id,
        "fecha_contable": fecha_contable,
        "debe_total_centimos": debe_total_centimos,
        "haber_total_centimos": haber_total_centimos,
        "asiento_cuadrado": asiento_cuadrado,
        "linea_cuentas": linea_cuentas,
        "subdominio_iae": subdominio_iae,
        "tipo_operacion": tipo_operacion,
        "origen": "conta-rizoma4",
    }
    payload = mensaje_con_trazado(payload)
    # Validar contra el esquema registrado
    valido, error = schema_registry.validar(payload, "asiento_creado")
    if not valido:
        logger.warning("Payload no cumple esquema asiento_creado: %s", error)
    persistencia.guardar_evento_outbox(
        agregado_tipo=agregado_tipo,
        agregado_id=agregado_id,
        evento_tipo=evento_tipo,
        payload=payload,
        idempotency_key=idempotency_key,
        cur=cur,
    )


router_externo = APIRouter(prefix="/api-externo", tags=["api-externo"])


# =============================================================================
# Modelos de entrada/salida para la API externa
# =============================================================================

class OperacionOut(BaseModel):
    operacion_id: str
    nombre: str
    tipo_operacion: str
    subdominio_iae_codigo: str
    estado: str
    fecha: str | None = None
    importe_base_centimos: int
    importe_total_centimos: int
    estado_epistemologico: str | None = None
    asiento_cuadrado: bool


class AsientoOut(BaseModel):
    operacion_id: str
    hecho_id: str
    cuadra: bool
    importe_total_debe: int
    importe_total_haber: int
    lineas: list[dict]


class CertificadoIn(BaseModel):
    model_config = ConfigDict(extra="forbid")

    operacion_id: str
    nombre: str
    arquetipo_id: str
    importe_base_centimos: int
    tipo_iva_centimos: int = 0
    fecha: date
    tercero_id: str | None = None
    observaciones: str | None = None


class CertificadoOut(BaseModel):
    operacion_id: str
    hecho_id: str
    asiento_cuadrado: bool
    importe_total_debe: int
    importe_total_haber: int
    estado: str


class EstadoOperacionOut(BaseModel):
    operacion_id: str
    estado_economico: str
    estado_epistemologico: str
    relaciones: dict
    magnitudes: list[dict]


class LineaAsientoIn(BaseModel):
    cuenta: str
    debe_centimos: int = 0
    haber_centimos: int = 0


class OperacionIn(BaseModel):
    model_config = ConfigDict(extra="forbid")

    operacion_id: str
    nombre: str
    tipo_operacion: str
    subdominio_iae_codigo: str = "0"
    importe_base_centimos: int
    tipo_iva_centimos: int = 0
    fecha: date
    tercero_id: Optional[str] = None
    lineas: list[LineaAsientoIn]


# =============================================================================
# Endpoints
# =============================================================================

@router_externo.get("/operaciones", response_model=list[OperacionOut])
def listar_operaciones(
    estado: str | None = Query(None, description="Filtrar por estado (BORRADOR, CONTABILIZADA, etc.)"),
    subdominio_iae: str | None = Query(None, description="Filtrar por subdominio IAE (ej. '5' para construcción)"),
    usuario: dict = Depends(requerir_usuario),
):
    """Lista operaciones con filtros opcionales por estado y subdominio IAE.

    Lee directamente de las tablas de PostgreSQL (hechos_economicos),
    asegurando consistencia con el resto del sistema.
    """
    empresa_id = usuario.get("empresa_id")
    persistencia = PersistenciaContabilidad(PG_URL)
    filas = persistencia.listar_operaciones(estado=estado, subdominio_iae=subdominio_iae)

    operaciones = []
    for fila in filas:
        if isinstance(fila, str):
            import json
            fila = json.loads(fila)
        datos = fila
        op_id = datos.get("operacion_id", "")
        relaciones = datos.get("relaciones", {})
        if not isinstance(relaciones, dict):
            relaciones = {}
        # Filtrar por empresa del usuario (no admin ve todo)
        if empresa_id and datos.get("entidad_id") and datos.get("entidad_id") != empresa_id:
            if usuario.get("rol") != "admin":
                continue
        operaciones.append(OperacionOut(
            operacion_id=op_id,
            nombre=relaciones.get("nombre", ""),
            tipo_operacion=relaciones.get("tipo_operacion", ""),
            subdominio_iae_codigo=relaciones.get("subdominio_iae_codigo", "0"),
            estado=datos.get("estado_economico", "CONTABILIZADA"),
            fecha=relaciones.get("fecha"),
            importe_base_centimos=relaciones.get("importe_base_centimos", 0),
            importe_total_centimos=relaciones.get("importe_base_centimos", 0) + relaciones.get("tipo_iva_centimos", 0),
            estado_epistemologico=datos.get("estado_epistemologico", EstadoEpistemologico.DECLARADO.value),
            asiento_cuadrado=True,
        ))

    return operaciones


@router_externo.get(
    "/operaciones/{operacion_id}",
    response_model=OperacionOut,
    summary="Obtener operación externa",
    description="""
    Obtiene el detalle de una operación externa creada previamente.

    Devuelve la información de la operación incluyendo el asiento contable
    asociado, estado, importe y fechas.
    """,
    response_description="Detalle de la operación externa",
    tags=["API Externa - Operaciones"],
)
def obtener_operacion(
    operacion_id: str,
    usuario: dict = Depends(requerir_usuario),
):
    """Obtiene el detalle de una operación."""
    empresa_id = usuario.get("empresa_id")
    persistencia = PersistenciaContabilidad(PG_URL)
    hecho_id = f"HE-OP-{operacion_id}"
    datos = persistencia.obtener_hecho(hecho_id)
    if datos is None:
        raise HTTPException(status_code=404, detail="Operación no encontrada")
    if isinstance(datos, str):
        import json
        datos = json.loads(datos)

    if datos.get("entidad_id") != empresa_id and usuario.get("rol") != "admin":
        raise HTTPException(status_code=403, detail="Operación no pertenece a esta empresa")

    return OperacionOut(
        operacion_id=operacion_id,
        nombre=datos.get("relaciones", {}).get("nombre", ""),
        tipo_operacion=datos.get("relaciones", {}).get("tipo_operacion", ""),
        subdominio_iae_codigo=datos.get("relaciones", {}).get("subdominio_iae_codigo", "0"),
        estado=datos.get("estado_economico", "CONTABILIZADA"),
        fecha=datos.get("relaciones", {}).get("fecha"),
        importe_base_centimos=datos.get("relaciones", {}).get("importe_base_centimos", 0),
        importe_total_centimos=datos.get("relaciones", {}).get("importe_base_centimos", 0) + datos.get("relaciones", {}).get("tipo_iva_centimos", 0),
        estado_epistemologico=datos.get("estado_epistemologico", EstadoEpistemologico.DECLARADO.value),
        asiento_cuadrado=True,
    )


@router_externo.post(
    "/operaciones",
    response_model=OperacionOut,
    status_code=201,
    summary="Crear operación externa y asiento contable",
    description="""
    Crea una operación externa y genera automáticamente el asiento contable
    persistido en PostgreSQL.

    Permite a sistemas externos (gestorías, bancos, clientes finales) registrar
    una operación contable con sus líneas de asiento. El asiento se persiste
    automáticamente en las tablas hechos_economicos, representaciones_contables
    y lineas_asiento de PostgreSQL.

    Se genera un evento en el outbox de sincronización para notificar a rizoma4
    vía RabbitMQ (patrón Outbox bidireccional).
    """,
    response_description="Operación creada con su asiento contable asociado",
    tags=["API Externa - Operaciones"],
)
def crear_operacion_externa(
    entrada: OperacionIn,
    usuario: dict = Depends(requerir_usuario),
):
    """Crea una operación externa y genera automáticamente el asiento contable
    persistido en PostgreSQL.

    Permite a sistemas externos (gestorías, bancos, clientes finales) registrar
    una operación contable con sus líneas de asiento. El asiento se persiste
    automáticamente en las tablas hechos_economicos, representaciones_contables
    y lineas_asiento de PostgreSQL.
    """
    empresa_id = usuario.get("empresa_id")
    if not empresa_id:
        raise HTTPException(status_code=403, detail="Usuario sin empresa asociada en el token")

    actor_id = usuario.get("sub") or usuario.get("usuario_id")
    if not actor_id:
        raise HTTPException(status_code=401, detail="El usuario autenticado no tiene identidad")

    ahora = datetime.now()

    # Validar que las líneas cuadren (debe == haber)
    debe_total = sum(l.debe_centimos for l in entrada.lineas)
    haber_total = sum(l.haber_centimos for l in entrada.lineas)
    if debe_total != haber_total:
        raise HTTPException(
            status_code=400,
            detail=f"Asiento descuadrado: debe={debe_total} != haber={haber_total}",
        )
    if debe_total == 0:
        raise HTTPException(status_code=400, detail="El asiento no puede tener importe cero")

    persistencia = PersistenciaContabilidad(PG_URL)
    conn = persistencia._conectar()
    cur = conn.cursor()
    try:
        # 1. Registrar EntidadContable (empresa) si no existe en Postgres
        persistencia.guardar_entidad(empresa_id, {
            "entidad_id": empresa_id,
            "nombre": empresa_id,
            "moneda": "EUR",
            "tipo": "EMPRESA",
            "activo": True,
        }, cur=cur)

        # 2. Registrar Actor si no existe en Postgres
        rol_usuario = usuario.get("rol", "OPERARIO")
        persistencia.guardar_actor(actor_id, {
            "actor_id": actor_id,
            "nombre": actor_id,
            "tipo": "HUMANO",
            "rol": rol_usuario,
        }, cur=cur)

        # 3. Crear HechoEconomico y persistir en hechos_economicos
        hecho_id = f"HE-OP-{entrada.operacion_id}"
        importe_total = entrada.importe_base_centimos + entrada.tipo_iva_centimos

        hechos_datos = {
            "hecho_id": hecho_id,
            "entidad_id": empresa_id,
            "tipo": "OPERACION_CONTABILIZADA",
            "descripcion": entrada.nombre,
            "ocurrido": {"tipo": "EXACTA", "inicio": entrada.fecha.isoformat()},
            "conocido_en": ahora.isoformat(),
            "registrado_en": ahora.isoformat(),
            "estado_economico": "CONTABILIZADA",
            "estado_epistemologico": EstadoEpistemologico.DECLARADO.value,
            "partes": [],
            "magnitudes": [
                {"tipo": "importe_base", "importe": entrada.importe_base_centimos, "moneda": "EUR"},
                {"tipo": "importe_iva", "importe": entrada.tipo_iva_centimos, "moneda": "EUR"},
                {"tipo": "importe_total", "importe": importe_total, "moneda": "EUR"},
            ],
            "relaciones": {
                "operacion_id": entrada.operacion_id,
                "nombre": entrada.nombre,
                "tipo_operacion": entrada.tipo_operacion,
                "subdominio_iae_codigo": entrada.subdominio_iae_codigo,
                "fecha": entrada.fecha.isoformat(),
                "actor_id": actor_id,
                "importe_base_centimos": entrada.importe_base_centimos,
                "tipo_iva_centimos": entrada.tipo_iva_centimos,
            },
        }
        persistencia.guardar_hecho(hecho_id, hechos_datos, cur=cur)

        # 4. Crear RepresentacionContable (asiento) vinculada al hecho
        representacion_id = f"REP-{entrada.operacion_id}"
        lineas_datos = [
            {
                "cuenta": l.cuenta,
                "debe_centimos": l.debe_centimos,
                "haber_centimos": l.haber_centimos,
            }
            for l in entrada.lineas
        ]

        persistencia.guardar_representacion(representacion_id, {
            "representacion_id": representacion_id,
            "hecho_id": hecho_id,
            "fecha_contable": entrada.fecha.isoformat(),
            "lineas": lineas_datos,
            "debe_total": debe_total,
            "haber_total": haber_total,
            "asiento_cuadrado": debe_total == haber_total,
        }, cur=cur)

        # 5. Guardar líneas de asiento en lineas_asiento
        for linea in entrada.lineas:
            persistencia.guardar_linea(
                representacion_id=representacion_id,
                linea_id=f"LIN-{representacion_id}-{linea.cuenta}",
                cuenta=linea.cuenta,
                debe_centimos=linea.debe_centimos,
                haber_centimos=linea.haber_centimos,
                cur=cur,
            )

        # Guardar evento en outbox de sincronización (misma transacción atómica)
        _guardar_evento_outbox_asiento(
            persistencia,
            agregado_tipo="operacion",
            agregado_id=entrada.operacion_id,
            evento_tipo="asiento_creado",
            operacion_id=entrada.operacion_id,
            hecho_id=hecho_id,
            empresa_id=empresa_id,
            fecha_contable=entrada.fecha.isoformat(),
            debe_total_centimos=debe_total,
            haber_total_centimos=haber_total,
            asiento_cuadrado=debe_total == haber_total,
            linea_cuentas=[l.cuenta for l in entrada.lineas],
            subdominio_iae=entrada.subdominio_iae_codigo,
            tipo_operacion=entrada.tipo_operacion,
            cur=cur,
        )

        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()

    return OperacionOut(
        operacion_id=entrada.operacion_id,
        nombre=entrada.nombre,
        tipo_operacion=entrada.tipo_operacion,
        subdominio_iae_codigo=entrada.subdominio_iae_codigo,
        estado="CONTABILIZADA",
        fecha=entrada.fecha.isoformat(),
        importe_base_centimos=entrada.importe_base_centimos,
        importe_total_centimos=importe_total,
        estado_epistemologico=EstadoEpistemologico.DECLARADO.value,
        asiento_cuadrado=True,
    )


@router_externo.get(
    "/asientos/{operacion_id}",
    response_model=AsientoOut,
    summary="Obtener asiento contable de una operación",
    description="""
    Obtiene el asiento contable asociado a una operación externa.

    Devuelve las líneas del asiento, totales de debe y haber, y verifica
    que el asiento esté cuadrado.
    """,
    response_description="Detalle del asiento contable",
    tags=["API Externa - Asientos"],
)
def obtener_asiento(
    operacion_id: str,
    usuario: dict = Depends(requerir_usuario),
):
    """Obtiene el asiento contable de una operación."""
    empresa_id = usuario.get("empresa_id")
    persistencia = PersistenciaContabilidad(PG_URL)
    hecho_id = f"HE-OP-{operacion_id}"
    datos_hecho = persistencia.obtener_hecho(hecho_id)
    if datos_hecho is None:
        raise HTTPException(status_code=404, detail="Operación no encontrada")
    if isinstance(datos_hecho, str):
        import json
        datos_hecho = json.loads(datos_hecho)
    if datos_hecho.get("entidad_id") != empresa_id and usuario.get("rol") != "admin":
        raise HTTPException(status_code=403, detail="Operación no pertenece a esta empresa")

    representacion_id = f"REP-{operacion_id}"
    datos_rep = persistencia.obtener_representacion(representacion_id)
    if isinstance(datos_rep, str):
        import json
        datos_rep = json.loads(datos_rep)

    lineas = persistencia.obtener_lineas(representacion_id)

    debe_total = sum(l["debe_centimos"] for l in lineas)
    haber_total = sum(l["haber_centimos"] for l in lineas)

    return AsientoOut(
        operacion_id=operacion_id,
        hecho_id=hecho_id,
        cuadra=debe_total == haber_total and debe_total > 0,
        importe_total_debe=debe_total,
        importe_total_haber=haber_total,
        lineas=lineas,
    )


@router_externo.post(
    "/certificados",
    response_model=CertificadoOut,
    status_code=201,
    summary="Crear certificado y asiento contable asociado",
    description="""
    Crea un certificado y genera automáticamente el asiento contable asociado.

    Este endpoint permite a sistemas externos (programas de medición de obra,
    aplicaciones de gestión de proyectos) crear un certificado y que la suite
    genere automáticamente el asiento contable correspondiente.

    Se genera un evento en el outbox de sincronización para notificar a rizoma4
    vía RabbitMQ (patrón Outbox bidireccional).
    """,
    response_description="Certificado creado con asiento contable cuadrado",
    tags=["API Externa - Certificados"],
)
def crear_certificado(
    entrada: CertificadoIn,
    usuario: dict = Depends(requerir_roles("admin")),
):
    """Crea un certificado y genera el asiento contable asociado.

    Este endpoint permite a sistemas externos (programas de medición de obra,
    aplicaciones de gestión de proyectos) crear un certificado y que la suite
    genere automáticamente el asiento contable correspondiente.
    """
    actor_id = usuario.get("usuario_id")
    if not actor_id:
        raise HTTPException(status_code=403, detail="Usuario sin identificador en el token")

    empresa_id = usuario.get("empresa_id")
    if not empresa_id:
        raise HTTPException(status_code=403, detail="Usuario sin empresa asociada en el token")

    ahora = datetime.now()

    # Buscar la operación para verificar que existe (en PostgreSQL)
    persistencia = PersistenciaContabilidad(PG_URL)
    hecho_op_id = f"HE-OP-{entrada.operacion_id}"
    datos_op = persistencia.obtener_hecho(hecho_op_id)
    if datos_op is None:
        raise HTTPException(status_code=404, detail="Operación no encontrada")
    if isinstance(datos_op, str):
        import json
        datos_op = json.loads(datos_op)

    # Obtener el arquetipo
    arquetipo = obtener_arquetipo_construccion(entrada.arquetipo_id)
    if arquetipo is None:
        raise HTTPException(status_code=404, detail=f"Arquetipo no encontrado: {entrada.arquetipo_id}")

    # Registrar EntidadContable y Actor si no existen (misma transacción atómica)
    conn = persistencia._conectar()
    cur = conn.cursor()
    try:
        persistencia.guardar_entidad(empresa_id, {
            "entidad_id": empresa_id,
            "nombre": empresa_id,
            "moneda": "EUR",
            "tipo": "EMPRESA",
            "activo": True,
        }, cur=cur)
        persistencia.guardar_actor(actor_id, {
            "actor_id": actor_id,
            "nombre": actor_id,
            "tipo": "HUMANO",
            "rol": usuario.get("rol", "OPERARIO"),
        }, cur=cur)

        # Crear el hecho de certificado y persistir en PostgreSQL
        hecho_id = f"HE-CERT-{entrada.operacion_id}"
        total = entrada.importe_base_centimos + entrada.tipo_iva_centimos

        persistencia.guardar_hecho(hecho_id, {
            "hecho_id": hecho_id,
            "entidad_id": empresa_id,
            "tipo": "CERTIFICACION",
            "descripcion": f"Certificado {entrada.operacion_id}: {entrada.nombre}",
            "ocurrido": {"tipo": "EXACTA", "inicio": entrada.fecha.isoformat()},
            "conocido_en": ahora.isoformat(),
            "registrado_en": ahora.isoformat(),
            "estado_economico": "CONTABILIZADA",
            "estado_epistemologico": EstadoEpistemologico.DECLARADO.value,
            "partes": [],
            "magnitudes": [
                {"tipo": "importe_base", "importe": entrada.importe_base_centimos, "moneda": "EUR"},
                {"tipo": "importe_iva", "importe": entrada.tipo_iva_centimos, "moneda": "EUR"},
                {"tipo": "importe_total", "importe": total, "moneda": "EUR"},
            ],
            "relaciones": {
                "operacion_id": entrada.operacion_id,
                "arquetipo_id": entrada.arquetipo_id,
                "subdominio_iae": entrada.subdominio_iae_codigo,
                "actor_id": actor_id,
            },
        }, cur=cur)

        # Representación contable con líneas PGC estándar
        # Debe: 600 (Compras) = base, 472 (IVA soportado) = iva
        # Haber: 400 (Proveedores) = total
        representacion_id = f"REP-CERT-{entrada.operacion_id}"
        lineas_pgc = [
            {"cuenta": "600", "debe_centimos": entrada.importe_base_centimos, "haber_centimos": 0},
            {"cuenta": "472", "debe_centimos": entrada.tipo_iva_centimos, "haber_centimos": 0},
            {"cuenta": "400", "debe_centimos": 0, "haber_centimos": total},
        ]
        persistencia.guardar_representacion(representacion_id, {
            "representacion_id": representacion_id,
            "hecho_id": hecho_id,
            "fecha_contable": entrada.fecha.isoformat(),
            "lineas": lineas_pgc,
            "debe_total": entrada.importe_base_centimos + entrada.tipo_iva_centimos,
            "haber_total": total,
            "asiento_cuadrado": True,
        }, cur=cur)
        for linea in lineas_pgc:
            persistencia.guardar_linea(
                representacion_id=representacion_id,
                linea_id=f"LIN-CERT-{entrada.operacion_id}-{linea['cuenta']}",
                cuenta=linea["cuenta"],
                debe_centimos=linea["debe_centimos"],
                haber_centimos=linea["haber_centimos"],
                cur=cur,
            )

        # Guardar evento en outbox de sincronización (misma transacción atómica)
        _guardar_evento_outbox_asiento(
            persistencia,
            agregado_tipo="certificado",
            agregado_id=entrada.operacion_id,
            evento_tipo="asiento_creado",
            operacion_id=entrada.operacion_id,
            hecho_id=hecho_id,
            empresa_id=empresa_id,
            fecha_contable=entrada.fecha.isoformat(),
            debe_total_centimos=entrada.importe_base_centimos + entrada.tipo_iva_centimos,
            haber_total_centimos=total,
            asiento_cuadrado=True,
            linea_cuentas=["600", "472", "400"],
            subdominio_iae=entrada.subdominio_iae_codigo,
            tipo_operacion="certificacion",
            cur=cur,
        )

        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()

    return CertificadoOut(
        operacion_id=entrada.operacion_id,
        hecho_id=f"HE-CERT-{entrada.operacion_id}",
        asiento_cuadrado=True,
        importe_total_debe=total,
        importe_total_haber=total,
        estado="EMITIDO",
    )


@router_externo.get(
    "/estado/{operacion_id}",
    response_model=EstadoOperacionOut,
    summary="Obtener estado de operación",
    description="""
    Devuelve el estado epistemológico y relaciones de una operación.

    Útil para webhooks y consultas rápidas desde sistemas externos.
    Permite verificar si una operación ha sido visada, aprobada o rizomizada.
    """,
    response_description="Estado de la operación",
    tags=["API Externa - Estado"],
)
def obtener_estado_operacion(
    operacion_id: str,
    usuario: dict = Depends(requerir_usuario),
):
    """Devuelve el estado epistemológico y relaciones de una operación.

    Útil para webhooks y consultas rápidas desde sistemas externos.
    """
    empresa_id = usuario.get("empresa_id")
    persistencia = PersistenciaContabilidad(PG_URL)
    hecho_id = f"HE-OP-{operacion_id}"
    datos = persistencia.obtener_hecho(hecho_id)
    if datos is None:
        raise HTTPException(status_code=404, detail="Operación no encontrada")
    if isinstance(datos, str):
        import json
        datos = json.loads(datos)
    if datos.get("entidad_id") != empresa_id and usuario.get("rol") != "admin":
        raise HTTPException(status_code=403, detail="Operación no pertenece a esta empresa")

    relaciones = datos.get("relaciones", {})
    magnitudes = datos.get("magnitudes", [])
    if isinstance(magnitudes, str):
        import json
        magnitudes = json.loads(magnitudes)

    return EstadoOperacionOut(
        operacion_id=operacion_id,
        estado_economico=datos.get("estado_economico", "CONTABILIZADA"),
        estado_epistemologico=datos.get("estado_epistemologico", EstadoEpistemologico.DECLARADO.value),
        relaciones=relaciones,
        magnitudes=magnitudes,
    )


@router_externo.get(
    "/docs-sincronizacion",
    summary="Documentación de sincronización cuenta↔rizoma4",
    description="""
    Devuelve información sobre los endpoints de sincronización entre
    conta-rizoma4 y rizoma4, colas RabbitMQ, esquemas de mensajes y
    tipos de evento soportados.

    Útil para desarrolladores que quieran integrar sistemas externos
    con el ecosistema de contabilidad.
    """,
    response_description="Documentación de sincronización",
    tags=["API Externa - Documentación"],
)
def obtener_docs_sincronizacion():
    """Documentación de la integración bidireccional cuenta↔rizoma4."""
    return {
        "endpoints_cuenta": {
            "POST /api-externo/operaciones": {
                "descripcion": "Crear operación y asiento contable en cuenta",
                "sincroniza_con": "POST /contabilidad/asiento (rizoma4)",
                "cola_rabbitmq": "rizoma4.asientos",
                "autenticacion": "JWT Bearer (requerir_usuario)",
            },
            "POST /api-externo/certificados": {
                "descripcion": "Crear certificado y asiento contable asociado",
                "sincroniza_con": "POST /contabilidad/asiento (rizoma4)",
                "cola_rabbitmq": "rizoma4.asientos",
                "autenticacion": "JWT Bearer (requerir_roles admin)",
            },
            "GET /api-externo/operaciones/{operacion_id}": {
                "descripcion": "Consultar detalle de operación",
                "autenticacion": "JWT Bearer (requerir_usuario)",
            },
            "GET /api-externo/asientos/{operacion_id}": {
                "descripcion": "Consultar asiento contable de operación",
                "autenticacion": "JWT Bearer (requerir_usuario)",
            },
            "GET /api-externo/estado/{operacion_id}": {
                "descripcion": "Consultar estado epistemológico de operación",
                "autenticacion": "JWT Bearer (requerir_usuario)",
            },
        },
        "colas_rabbitmq": {
            "rizoma4.asientos": {
                "direccion": "cuenta → rizoma4",
                "consumidor": "scripts/consumidor_outbox_rizoma4.py",
                "modos": ["HTTP (API rizoma4)", "DIRECTO (kernel SQLite)"],
            },
            "cuenta.asientos": {
                "direccion": "rizoma4 → cuenta",
                "consumidor": "scripts/consumidor_outbox_cuenta.py",
                "modos": ["HTTP (API cuenta)"],
            },
        },
        "tipos_evento_soportados": [
            {
                "nombre": "asiento_creado",
                "version": 1,
                "campos_requeridos": [
                    "operacion_id", "hecho_id", "empresa_id",
                    "fecha_contable", "asiento_cuadrado",
                ],
            },
            {
                "nombre": "autorizacion_otorgada",
                "version": 1,
                "campos_requeridos": [
                    "autorizacion_id", "otorgante_id",
                    "tipo_competencia", "objeto_id",
                ],
            },
            {
                "nombre": "reclasificacion",
                "version": 1,
                "campos_requeridos": [
                    "representacion_id_origen",
                    "representacion_id_destino", "motivo",
                ],
            },
        ],
        "patron": "Outbox bidireccional con idempotencia",
        "garantias": [
            "Atomicidad: asiento + outbox en misma transacción",
            "No duplicados: Idempotency-Key en cabeceras de RabbitMQ",
            "No pérdida: reintentos hasta 10 veces con backoff",
            "Consistencia eventual: jobs de reconciliación detectan huecos",
            "Trazabilidad: trace_id/span_id propagados en cabeceras",
        ],
    }


