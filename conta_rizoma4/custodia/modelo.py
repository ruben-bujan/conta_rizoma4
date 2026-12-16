# -*- coding: utf-8 -*-
"""Modelo de custodia: obras, operarios, leases, documentos."""
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date, datetime
from typing import Optional


class CustodiaError(Exception):
    """Error en el proceso de custodia."""


@dataclass(frozen=True)
class Obra:
    obra_id: str
    empresa_id: str
    nombre: str
    cliente_nif: Optional[str] = None
    presupuesto_centimos: Optional[int] = None
    fecha_inicio: Optional[date] = None
    fecha_fin: Optional[date] = None
    estado: str = "activa"
    config_sync: dict = field(default_factory=dict)


@dataclass(frozen=True)
class Operario:
    operario_id: str
    empresa_id: str
    nombre: str
    rol: str  # "aux_obra" | "jefe_obra" | "jefe_prod" | "central" | "auditor"
    email: Optional[str] = None
    certificado: Optional[str] = None
    activo: bool = True


@dataclass(frozen=True)
class Lease:
    lease_id: str
    empresa_id: str
    obra_id: Optional[str]
    tipo: str  # "asiento" | "visado"
    indice_reservado: int
    operario: str
    estado: str  # "CONCEDIDO" | "USADO" | "EXPIRADO" | "CANCELADO"
    creado_en: datetime
    expira_en: datetime
    renovado_en: Optional[datetime] = None
    usado_en: Optional[datetime] = None


@dataclass(frozen=True)
class Documento:
    id: int
    empresa_id: str
    obra_id: Optional[str]
    hash_cas: str
    tipo: str
    nombre: Optional[str]
    tamano_bytes: Optional[int]
    subido_por: Optional[str]


# ─── Construcción (INCIVSA, IAE División 5) ──────────────────────────────


@dataclass(frozen=True)
class PartidaPresupuesto:
    partida_id: str
    actividad_id: str
    codigo_capitulo: str
    descripcion: str
    unidad_medida: str
    cantidad_presupuestada_centimos: int = 0
    precio_unitario_presupuesto_centimos: int = 0
    cantidad_ejecutada_centimos: int = 0
    estado: str = "PRESUPUESTADO"


@dataclass(frozen=True)
class Medicion:
    medicion_id: str
    actividad_id: str
    partida_id: str
    cantidad_medida_centimos: int
    fecha_medicion: date
    estado: str = "BORRADOR"
    observaciones: Optional[str] = None


@dataclass(frozen=True)
class Certificado:
    certificado_id: str
    actividad_id: str
    numero_certificado: str
    fecha_emision: date
    importe_base_centimos: int
    tipo_iva_centimos: int
    fecha_vencimiento: Optional[date] = None
    estado: str = "BORRADOR"
    motivo_no_facturacion: Optional[str] = None
    notas: Optional[str] = None


@dataclass(frozen=True)
class Subcontrata:
    subcontrata_id: str
    empresa_id: str
    tercero_id: str
    especialidad: str
    fecha_contrato: Optional[date] = None
    activo: bool = True


# ─── Comercio (IAE División 6) ───────────────────────────────────────────


@dataclass(frozen=True)
class Establecimiento:
    establecimiento_id: str
    nombre: str
    direccion: Optional[str] = None
    municipio: Optional[str] = None
    codigo_postal: Optional[str] = None
    activo: bool = True
    subdominio_iae_codigo: str = "6"


@dataclass(frozen=True)
class LineaPedido:
    linea_id: str
    pedido_id: str
    producto: str
    cantidad_centimos: int = 0
    precio_unitario_centimos: int = 0
    tipo_iva_centimos: int = 2100


@dataclass(frozen=True)
class Pedido:
    pedido_id: str
    establecimiento_id: str
    tercero_id: str
    tipo: str  # "VENTA" | "COMPRA"
    fecha_pedido: date
    estado: str = "BORRADOR"
    observaciones: Optional[str] = None


@dataclass(frozen=True)
class Albaran:
    albaran_id: str
    pedido_id: str
    establecimiento_id: str
    cliente_id: str
    fecha_emision: date
    importe_base_centimos: int
    tipo_iva_centimos: int
    estado: str = "BORRADOR"
    observaciones: Optional[str] = None


# ─── Transporte (IAE División 7) ─────────────────────────────────────────


@dataclass(frozen=True)
class Vehiculo:
    vehiculo_id: str
    matricula: str
    marca: Optional[str] = None
    modelo: Optional[str] = None
    tipo: Optional[str] = None
    activo: bool = True
    subdominio_iae_codigo: str = "7"


@dataclass(frozen=True)
class Conductor:
    conductor_id: str
    nombre: str
    nif: Optional[str] = None
    licencia: Optional[str] = None
    activo: bool = True


@dataclass(frozen=True)
class Ruta:
    ruta_id: str
    origen: str
    destino: str
    distancia_km_centimos: int = 0
    activo: bool = True


@dataclass(frozen=True)
class Flete:
    flete_id: str
    vehiculo_id: str
    conductor_id: str
    ruta_id: str
    cliente_id: str
    fecha_servicio: date
    importe_base_centimos: int
    tipo_iva_centimos: int = 2100
    estado: str = "BORRADOR"
    observaciones: Optional[str] = None


# ─── Operativo sectorial genérico (todos los subdominios IAE) ─────────────


@dataclass(frozen=True)
class UnidadOperativaSectorial:
    unidad_id: str
    nombre: str
    subdominio_iae_codigo: str
    direccion: Optional[str] = None
    municipio: Optional[str] = None
    codigo_postal: Optional[str] = None
    activo: bool = True


@dataclass(frozen=True)
class LineaOperacionSectorial:
    linea_id: str
    operacion_id: str
    concepto: str
    cantidad_centimos: int = 0
    precio_unitario_centimos: int = 0
    tipo_iva_centimos: int = 2100


@dataclass(frozen=True)
class OperacionSectorial:
    operacion_id: str
    unidad_id: str
    tipo_operacion: str  # venta | compra | servicio | gasto | cobro | pago | etc.
    tercero_id: Optional[str] = None
    fecha: Optional[date] = None
    importe_base_centimos: int = 0
    tipo_iva_centimos: int = 2100
    estado: str = "BORRADOR"
    observaciones: Optional[str] = None


# ─── Programación por camino crítico (CPM/PERT) ───────────────────────────


@dataclass(frozen=True)
class ActividadProgramadaCustodia:
    actividad_id: str
    nombre: str
    tipo_actividad: str = "servicio"
    subdominio_iae_codigo: str = "0"
    duracion_horas: Optional[int] = None
    duracion_unidad: str = "DIAS"
    fecha_inicio_plan: Optional[date] = None
    fecha_fin_plan: Optional[date] = None
    fecha_inicio_real: Optional[date] = None
    fecha_fin_real: Optional[date] = None
    estado: str = "PROPUESTA"
    prioridad: int = 0
    es_critico: bool = False
    holgura_total: int = 0
    holgura_libre: int = 0
    fecha_inicio_temprano: Optional[date] = None
    fecha_fin_temprano: Optional[date] = None
    fecha_inicio_tardio: Optional[date] = None
    fecha_fin_tardia: Optional[date] = None
    observaciones: str = ""


@dataclass(frozen=True)
class PrecedenciaActividadCustodia:
    prelacion_id: str
    actividad_origen_id: str
    actividad_destino_id: str
    tipo_prelacion: str = "FS"
    retardo_horas: int = 0
    porcentaje_superposicion: int = 0
    obligatoria: bool = True


@dataclass(frozen=True)
class HitoCustodia:
    hito_id: str
    nombre: str
    actividad_id: Optional[str] = None
    tipo: str = "REVISION"
    fecha_planificada: Optional[date] = None
    fecha_real: Optional[date] = None
    critico: bool = False

