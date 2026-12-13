# -*- coding: utf-8 -*-
"""
Casos de uso de Construcción — Dominio IAE División 5.
=====================================================

Casos de uso para alta de obra, medición y certificación que se apoyan en el
núcleo rizomático existente (NucleoEpistemicoContable) y en los arquetipos
sectoriales de construcción (ARQUETIPOS_CONSTRUCCION) sin modificar los 41
arquetipos PGC ni el núcleo.

Cada caso de uso:
  1. Registra un HechoEconomico en el núcleo (trazabilidad rizomática)
  2. Cuando procede, genera una RepresentacionContable aplicando el arquetipo
     sectorial sobre cuentas PGC existentes
  3. Devuelve el resultado para que la API o el llamador decida visado/aprobación
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date, datetime
from decimal import Decimal, ROUND_HALF_UP
from typing import Optional

from ..entidades.contables import (
    Actor,
    Autorizacion,
    EstadoRepresentacion,
    Linea,
    RepresentacionContable,
    Rol,
)
from ..entidades.construccion import (
    Obra,
    PartidaPresupuesto,
    Medicion,
    Certificado,
    EstadoObra,
    EstadoMedicion,
    EstadoCertificado,
)
from ..entidades.economicas import (
    EntidadContable,
    FechaEconomica,
    HechoEconomico,
    EstadoEpistemologico,
    Magnitud,
    Tercero,
)
from ..excepciones import ErrorDominio
from ..iae.arquetipos_construccion import (
    ARQUETIPOS_CONSTRUCCION,
    ArquetipoSectorial,
    obtener_arquetipo_construccion,
)
from ..iae.estructura_iae import SUBDOMINIOS_IAE
from ..servicios.nucleo import NucleoEpistemicoContable


class ErrorConstruccion(ErrorDominio):
    """Error específico del dominio de construcción."""


# =============================================================================
# Resultado de aplicación de arquetipo
# =============================================================================


@dataclass(frozen=True)
class AsientoPropuesto:
    """Asiento contable propuesto por un arquetipo sectorial."""

    arquetipo_id: str
    nombre_arquetipo: str
    lineas: tuple[Linea, ...]
    cuadra: bool
    importe_total_debe: int
    importe_total_haber: int
    requiere_revision_humana: bool = True
    documento_requerido: Optional[str] = None


def _centimos(valor: Decimal | int | float | None) -> int:
    """Convierte a céntimos enteros (redondeo comercial)."""
    if valor is None:
        return 0
    d = Decimal(str(valor))
    return int(d.quantize(Decimal("1"), rounding="ROUND_HALF_UP"))


def _aplicar_arquetipo_a_lineas(
    arquetipo: ArquetipoSectorial,
    datos_operacion: dict[str, Decimal],
) -> AsientoPropuesto:
    """
    Aplica un arquetipo sectorial a unos datos de operación generando líneas
    de asiento contable sobre cuentas PGC existentes.

    Reglas de distribución:
      - Si hay IVA repercutido (4721) en haber, la primera cuenta de debe
        recibe el importe TOTAL (base + IVA) porque el cliente paga el total.
      - Si hay IVA soportado (4720) en debe, la primera cuenta de haber
        recibe el importe TOTAL (base + IVA) porque el proveedor cobra el total.
      - Las cuentas intermedias (4720, 4721, 4750, 476, etc.) reciben sus
        importes específicos de IVA, retenciones o cotizaciones.

    Los asientos generados cumplen doble entrada cuadrada.
    """
    lineas: list[Linea] = []
    debe_total = 0
    haber_total = 0

    importe_base = datos_operacion.get("importe_base", Decimal("0"))
    tipo_iva = datos_operacion.get("tipo_iva", Decimal("0"))
    importe_iva = (importe_base * tipo_iva) / Decimal("100")
    importe_total = importe_base + importe_iva
    retencion_irpf = datos_operacion.get("retencion_irpf", Decimal("0"))

    debe_cuentas = list(arquetipo.cuentas_debe)
    haber_cuentas = list(arquetipo.cuentas_haber)

    # Detectar si hay IVA repercutido en haber o IVA soportado en debe
    hay_iva_repercutido_en_haber = any("4721" in c for c in haber_cuentas)
    hay_iva_soportado_en_debe = any("4720" in c for c in debe_cuentas)

    # --- Líneas de DEBE ---
    if debe_cuentas:
        primera_debe = debe_cuentas[0]
        # Si hay IVA repercutido en haber, el debe total incluye el IVA
        if hay_iva_repercutido_en_haber:
            monto_primera_debe = _centimos(importe_total)
        elif hay_iva_soportado_en_debe:
            # Si hay IVA soportado en debe, la primera cuenta de debe recibe el base
            monto_primera_debe = _centimos(importe_base)
        else:
            monto_primera_debe = _centimos(importe_base)

        lineas.append(Linea(primera_debe, debe=monto_primera_debe))
        debe_total += monto_primera_debe

        # Las cuentas de debe restantes reciben IVA soportado u otros cargos
        for cuenta in debe_cuentas[1:]:
            if "4720" in cuenta:  # IVA soportado
                monto = _centimos(importe_iva)
            elif "476" in cuenta:  # Seguridad social a cargo empresa
                monto = _centimos(datos_operacion.get("cotizacion_ss", Decimal("0")))
            else:
                monto = 0
            if monto > 0:
                lineas.append(Linea(cuenta, debe=monto))
                debe_total += monto

    # --- Líneas de HABER ---
    if haber_cuentas:
        primera_haber = haber_cuentas[0]
        # Si hay IVA soportado en debe, el haber total incluye el IVA
        if hay_iva_soportado_en_debe:
            monto_primera_haber = _centimos(importe_total)
        elif hay_iva_repercutido_en_haber:
            # Si hay IVA repercutido en haber, la primera cuenta de haber recibe el base
            monto_primera_haber = _centimos(importe_base)
        else:
            monto_primera_haber = _centimos(importe_base)

        lineas.append(Linea(primera_haber, haber=monto_primera_haber))
        haber_total += monto_primera_haber

        # Las cuentas de haber restantes reciben IVA repercutido, retenciones, etc.
        for cuenta in haber_cuentas[1:]:
            if "4721" in cuenta:  # IVA repercutido
                monto = _centimos(importe_iva)
            elif "4750" in cuenta:  # IRPF retenido
                monto = _centimos(retencion_irpf)
            else:
                monto = 0
            if monto > 0:
                lineas.append(Linea(cuenta, haber=monto))
                haber_total += monto

    cuadra = debe_total == haber_total

    return AsientoPropuesto(
        arquetipo_id=arquetipo.arquetipo_id,
        nombre_arquetipo=arquetipo.nombre,
        lineas=tuple(lineas),
        cuadra=cuadra,
        importe_total_debe=debe_total,
        importe_total_haber=haber_total,
        requiere_revision_humana=True,
        documento_requerido=(
            arquetipo.cuenta_especial_nota if arquetipo.requiere_documentacion else None
        ),
    )


# =============================================================================
# Caso de uso: Alta de obra
# =============================================================================


@dataclass(frozen=True)
class ResultadoAltaObra:
    obra: Obra
    hecho_id: str


def registrar_alta_obra(
    nucleo: NucleoEpistemicoContable,
    obra: Obra,
    actor_id: str,
    entidad_cliente: Optional[Tercero] = None,
) -> ResultadoAltaObra:
    """
    Da de alta una obra de construcción y registra su hecho económico en el
    núcleo rizomático.

    No genera asiento contable (la obra es una entidad operativa, no un
    movimiento contable por sí misma). El asiento se genera al emitir el
    certificado correspondiente.
    """
    if not nucleo:
        raise ErrorConstruccion("Núcleo contable es obligatorio")

    # Registrar el hecho económico de alta de obra
    magnitudes_lista: list[Magnitud] = []
    if obra.presupuesto_total is not None:
        magnitudes_lista.append(
            Magnitud(
                tipo="presupuesto_total",
                importe=_centimos(obra.presupuesto_total),
                moneda="EUR",
            )
        )

    hecho = HechoEconomico(
        hecho_id=f"HE-OBRA-{obra.obra_id}",
        entidad_id=obra.obra_id,
        tipo="OBRA_ALTA",
        descripcion=f"Alta de obra: {obra.nombre} ({obra.codigo_obra})",
        ocurrido=FechaEconomica(
            tipo="EXACTA",
            inicio=datetime.combine(
                obra.fecha_inicio or date.today(), datetime.min.time()
            ),
        ),
        conocido_en=datetime.now(),
        registrado_en=datetime.now(),
        estado_economico="PRESUPUESTADO",
        estado_epistemologico=EstadoEpistemologico.DECLARADO,
        partes=(),
        magnitudes=tuple(magnitudes_lista),
        relaciones={
            "codigo_obra": obra.codigo_obra,
            "subdominio_iae": obra.subdominio_iae_codigo,
            "expediente": obra.expediente or "",
        },
    )

    nucleo.registrar_hecho(hecho, actor_id)

    return ResultadoAltaObra(obra=obra, hecho_id=hecho.hecho_id)


# =============================================================================
# Caso de uso: Registro de medición
# =============================================================================


@dataclass(frozen=True)
class ResultadoMedicion:
    medicion: Medicion
    hecho_id: str


def registrar_medicion(
    nucleo: NucleoEpistemicoContable,
    medicion: Medicion,
    actor_id: str,
) -> ResultadoMedicion:
    """
    Registra una medición de avance de obra.

    Crea un HechoEconomico de tipo MEDICION en el núcleo. No genera asiento
    contable directamente; el asiento se genera al emitir el certificado que
    integre esta medición.
    """
    if not nucleo:
        raise ErrorConstruccion("Núcleo contable es obligatorio")

    hecho = HechoEconomico(
        hecho_id=f"HE-MEDICION-{medicion.medicion_id}",
        entidad_id=medicion.obra_id,
        tipo="MEDICION",
        descripcion=(
            f"Medición de obra {medicion.obra_id}, partida "
            f"{medicion.partida_id}: {medicion.cantidad_medida}"
        ),
        ocurrido=FechaEconomica(
            tipo="EXACTA",
            inicio=datetime.combine(medicion.fecha_medicion, datetime.min.time()),
        ),
        conocido_en=datetime.now(),
        registrado_en=datetime.now(),
        estado_economico="EN_EJECUCION",
        estado_epistemologico=EstadoEpistemologico.DECLARADO,
        partes=(),
        magnitudes=(
            Magnitud(
                tipo="cantidad_medida",
                importe=_centimos(medicion.cantidad_medida),
                moneda="EUR",
            ),
        ),
        relaciones={
            "obra_id": medicion.obra_id,
            "partida_id": medicion.partida_id,
            "estado": medicion.estado,
        },
    )

    nucleo.registrar_hecho(hecho, actor_id)

    return ResultadoMedicion(medicion=medicion, hecho_id=hecho.hecho_id)


# =============================================================================
# Caso de uso: Emisión de certificado con contabilización
# =============================================================================


@dataclass(frozen=True)
class ResultadoCertificado:
    certificado: Certificado
    hecho_id: str
    asiento_propuesto: AsientoPropuesto


def emitir_certificado_contabilizado(
    nucleo: NucleoEpistemicoContable,
    certificado: Certificado,
    actor_id: str,
    obra_subdominio_iae: str = "5",
    arquetipo_id: str = "ARC-CON-CERTIFICACION",
) -> ResultadoCertificado:
    """
    Emite un certificado de obra y genera el asiento contable propuesto
    aplicando el arquetipo sectorial seleccionado.

    Por defecto usa ARC-CON-CERTIFICACION (430 debe / 700 haber + 4721 haber).
    Si el certificado usa la cuenta especial 436 (obra ejecutada pendiente de
    facturar), se usa ARC-CON-OBRA-EJECUTADA-PENDIENTE (436 debe / 700 haber).

    El asiento queda como PROPUESTA; requiere visado y aprobación según la
    matriz de competencias del núcleo antes de registrarse.
    """
    if not nucleo:
        raise ErrorConstruccion("Núcleo contable es obligatorio")

    arquetipo = obtener_arquetipo_construccion(arquetipo_id)
    if arquetipo is None:
        raise ErrorConstruccion(
            f"Arquetipo de construcción no encontrado: {arquetipo_id}"
        )

    # Seleccionar arquetipo según uso de cuenta especial 436
    if certificado.usa_cuenta_436:
        arquetipo = obtener_arquetipo_construccion(
            "ARC-CON-OBRA-EJECUTADA-PENDIENTE"
        )
        if arquetipo is None:
            raise ErrorConstruccion(
                "Arquetipo ARC-CON-OBRA-EJECUTADA-PENDIENTE no encontrado"
            )

    # Preparar datos de operación para el arquetipo
    datos_operacion = {
        "importe_base": certificado.importe_base,
        "tipo_iva": certificado.tipo_iva,
        "retencion_irpf": certificado.importe_base * Decimal("0"),  # Sin IRPF por defecto
    }

    asiento = _aplicar_arquetipo_a_lineas(arquetipo, datos_operacion)

    if not asiento.cuadra:
        raise ErrorConstruccion(
            f"El asiento del arquetipo {arquetipo.arquetipo_id} no cuadra: "
            f"debe={asiento.importe_total_debe}, haber={asiento.importe_total_haber}"
        )

    # Registrar el hecho económico de certificación
    hecho = HechoEconomico(
        hecho_id=f"HE-CERT-{certificado.certificado_id}",
        entidad_id=certificado.obra_id,
        tipo="CERTIFICACION",
        descripcion=(
            f"Certificado {certificado.numero_certificado} de obra "
            f"{certificado.obra_id}: {certificado.importe_total} EUR"
        ),
        ocurrido=FechaEconomica(
            tipo="EXACTA",
            inicio=datetime.combine(certificado.fecha_emision, datetime.min.time()),
        ),
        conocido_en=datetime.now(),
        registrado_en=datetime.now(),
        estado_economico="CONTRASTADO_PARCIALMENTE",
        estado_epistemologico=EstadoEpistemologico.DECLARADO,
        partes=(),
        magnitudes=(
            Magnitud(
                tipo="importe_base",
                importe=_centimos(certificado.importe_base),
                moneda="EUR",
            ),
            Magnitud(
                tipo="importe_iva",
                importe=_centimos(certificado.importe_iva),
                moneda="EUR",
            ),
            Magnitud(
                tipo="importe_total",
                importe=_centimos(certificado.importe_total),
                moneda="EUR",
            ),
        ),
        relaciones={
            "certificado_id": certificado.certificado_id,
            "numero_certificado": certificado.numero_certificado,
            "codigo_iae_division": obra_subdominio_iae,
            "arquetipo_aplicado": arquetipo.arquetipo_id,
            "usa_cuenta_436": str(certificado.usa_cuenta_436),
        },
    )

    nucleo.registrar_hecho(hecho, actor_id)

    # Autorización por defecto para la representación propuesta
    autorizacion_id = f"AUT-CERT-{certificado.certificado_id}"
    nucleo.autorizaciones[autorizacion_id] = Autorizacion(
        autorizacion_id=autorizacion_id,
        actor_id=actor_id,
        competencia="CERTIFICACION_OBRA",
        alcance="PROPUESTA",
        otorgada_en=datetime.now(),
    )

    # Crear la representación contable propuesta
    representacion_id = f"REP-CERT-{certificado.certificado_id}"
    representacion = RepresentacionContable(
        representacion_id=representacion_id,
        hecho_ids=(hecho.hecho_id,),
        interpretacion_id="",
        decision_id="",
        criterio_ids=(),
        marco="PGC_ESPAÑOL",
        fecha_contable=datetime.combine(certificado.fecha_emision, datetime.min.time()),
        lineas=asiento.lineas,
        autorizacion_id=autorizacion_id,
        estado=EstadoRepresentacion.PROPUESTA,
    )

    return ResultadoCertificado(
        certificado=certificado,
        hecho_id=hecho.hecho_id,
        asiento_propuesto=asiento,
    )


# =============================================================================
# Caso de uso: Certificar una medición (flujo partida → medición → certificado → asiento)
# =============================================================================


@dataclass(frozen=True)
class ResultadoCertificarMedicion:
    certificado: Certificado
    hecho_id: str
    asiento_propuesto: AsientoPropuesto


def certificar_medicion(
    nucleo: NucleoEpistemicoContable,
    medicion: Medicion,
    partida: PartidaPresupuesto,
    actor_id: str,
    numero_certificado: str,
    fecha_emision: date,
    tipo_iva: Decimal = Decimal("21"),
    usa_cuenta_436: bool = False,
) -> ResultadoCertificarMedicion:
    """
    Certifica una medición de avance de obra.

    Flujo cerrado de construcción:
      1. Calcula el importe base de la medición a partir de la cantidad medida
         y el precio unitario de la partida de presupuesto.
      2. Crea un Certificado de avance con ese importe.
      3. Emite el certificado contabilizado aplicando el arquetipo
         ARC-CON-CERTIFICACION (430 debe / 700 haber + 4721 haber), o
         ARC-CON-OBRA-EJECUTADA-PENDIENTE si usa_cuenta_436 es True.

    El importe base se redondea a céntimos EUR con ROUND_HALF_UP (regla C3).
    """
    if not nucleo:
        raise ErrorConstruccion("Núcleo contable es obligatorio")

    # 1. Importe base = cantidad medida (unidades) × precio unitario (EUR)
    cantidad_unidades = Decimal(medicion.cantidad_medida_centimos) / Decimal(100)
    precio_eur = Decimal(partida.precio_unitario_presupuesto_centimos) / Decimal(100)
    importe_eur = cantidad_unidades * precio_eur
    importe_base_centimos = int(
        (importe_eur * Decimal(100)).quantize(Decimal("1"), rounding=ROUND_HALF_UP)
    )

    # 2. Construir el certificado (entidades del dominio: importe_base en EUR,
    #    tipo_iva en porcentaje Decimal)
    certificado = Certificado(
        certificado_id=f"CERT-{medicion.medicion_id}",
        obra_id=medicion.obra_id,
        numero_certificado=numero_certificado,
        fecha_emision=fecha_emision,
        importe_base=Decimal(importe_base_centimos) / Decimal(100),
        tipo_iva=tipo_iva,
        usa_cuenta_436=usa_cuenta_436,
        motivo_no_facturacion=(
            "Obra ejecutada pendiente de facturar por hito contractual no alcanzado"
            if usa_cuenta_436 else ""
        ),
    )

    # Registrar el actor y la entidad de la obra en el núcleo (requisito previo a los hechos)
    nucleo.registrar_actor(
        Actor(actor_id=actor_id, nombre=actor_id, tipo="HUMANO", rol=Rol.OPERARIO),
        ahora=datetime.now(),
    )
    nucleo.registrar_entidad(
        EntidadContable(
            entidad_id=medicion.obra_id,
            nombre=f"Obra {medicion.obra_id}",
            moneda="EUR",
        ),
        actor_id=actor_id,
        ahora=datetime.now(),
    )

    # 3. Emitir y contabilizar el certificado
    resultado = emitir_certificado_contabilizado(
        nucleo=nucleo,
        certificado=certificado,
        actor_id=actor_id,
    )

    return ResultadoCertificarMedicion(
        certificado=resultado.certificado,
        hecho_id=resultado.hecho_id,
        asiento_propuesto=resultado.asiento_propuesto,
    )
