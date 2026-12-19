# -*- coding: utf-8 -*-
"""
Seguridad operativa — ítem 5 de COLA_ESPERA.md (carencia D).
==========================================================

Implementa:

1. Rate limiting global por IP y endpoint: limita peticiones por ventana
   de tiempo para mitigar abuso de cargas y concurrencia.
2. Control de intentos de login fallidos: registra intentos fallidos por
   identificador y bloquea temporalmente tras N intentos.
3. Registro de eventos de seguridad: ledger inmutable de eventos de
   autenticación, autorización y denegación de acceso.

Ninguna función altera datos de usuarios ni el corpus forense. Todo es
infraestructura de observación y prevención que requiere configuración
y activación en el despliegue productivo.
"""

from __future__ import annotations

import time
from collections import defaultdict, deque
from dataclasses import dataclass, field
from datetime import datetime, timedelta, timezone
from threading import Lock
from typing import Optional

import psycopg

from ...config.postgresql import PG_URL


@dataclass(frozen=True)
class EventoSeguridad:
    """Evento de seguridad inmutable."""

    evento_id: str
    timestamp: datetime
    tipo: str  # "LOGIN_EXITOSO", "LOGIN_FALLIDO", "BLOQUEO_LOGIN", "DENEGACION_ACCESO", "RATE_LIMIT"
    actor_id: Optional[str]
    ip: str
    endpoint: str
    detalle: str


@dataclass
class RegistroIntentosLogin:
    """Control de intentos de login fallidos por identificador."""

    identificador: str
    intentos_fallidos: int = 0
    bloqueado_hasta: Optional[datetime] = None
    ultimo_intento: Optional[datetime] = None

    def registrar_intento_fallido(self, ahora: datetime, umbral: int = 5, ventana_bloqueo_min: int = 15) -> None:
        """Registra un intento fallido y actualiza el bloqueo si se supera el umbral."""
        self.intentos_fallidos += 1
        self.ultimo_intento = ahora
        if self.intentos_fallidos >= umbral:
            self.bloqueado_hasta = ahora + timedelta(minutes=ventana_bloqueo_min)

    def registrar_exito(self) -> None:
        """Resetea el contador tras un login exitoso."""
        self.intentos_fallidos = 0
        self.bloqueado_hasta = None
        self.ultimo_intento = None

    def esta_bloqueado(self, ahora: datetime) -> bool:
        """Retorna True si el identificador está bloqueado en este momento."""
        return (
            self.bloqueado_hasta is not None
            and ahora < self.bloqueado_hasta
        )


@dataclass
class RegistroRateLimit:
    """Control de rate limiting por IP y endpoint."""

    ip: str
    endpoint: str
    peticiones: deque[float] = field(default_factory=deque)

    def registrar(self, ahora_ts: float, ventana_seg: int = 60, max_peticiones: int = 100) -> bool:
        """
        Registra una petición y retorna True si se permite, False si excede el límite.

        Limpia peticiones fuera de la ventana antes de contar.
        """
        # Limpiar peticiones antiguas
        while self.peticiones and self.peticiones[0] <= ahora_ts - ventana_seg:
            self.peticiones.popleft()
        if len(self.peticiones) >= max_peticiones:
            return False
        self.peticiones.append(ahora_ts)
        return True


class GestorSeguridadOperativa:
    """
    Gestor central de seguridad operativa.

    Mantiene en memoria:
    - Intentos de login fallidos por identificador
    - Rate limiting por IP y endpoint
    - Eventos de seguridad (ledger inmutable)

    Persiste en PostgreSQL (migraciones 025 y 028) y mantiene una caché en
    memoria como respaldo cuando la base de datos no está disponible.
    """

    def __init__(self) -> None:
        self._intentos_login: dict[str, RegistroIntentosLogin] = {}
        self._rate_limit: dict[tuple[str, str], RegistroRateLimit] = {}
        self._eventos: list[EventoSeguridad] = []
        self._lock = Lock()
        self._contador_eventos = 0
        self._pg_url = PG_URL

    def _pg_conn(self):
        """Obtiene una conexión a PostgreSQL, o None si no está disponible."""
        try:
            return psycopg.connect(self._pg_url)
        except Exception:
            return None

    # ── Login ──────────────────────────────────────────────────────────

    def verificar_antes_de_login(
        self,
        identificador: str,
        ip: str,
        ahora: datetime,
        umbral: int = 5,
        ventana_bloqueo_min: int = 15,
    ) -> Optional[str]:
        """
        Verifica si un identificador puede intentar login.

        Retorna None si puede intentar, o un mensaje de bloqueo si está
        bloqueado por exceso de intentos fallidos.
        """
        estado_pg = self._leer_estado_login_pg(identificador)
        if estado_pg is not None:
            bloqueado_hasta = estado_pg.get("bloqueado_hasta")
            if (
                bloqueado_hasta is not None
                and ahora < bloqueado_hasta
            ):
                restantes = int((bloqueado_hasta - ahora).total_seconds())
                return (
                    f"Identificador bloqueado por intentos fallidos. "
                    f"Reintentar en {restantes} segundos."
                )

        # Caché en memoria
        with self._lock:
            registro = self._intentos_login.get(identificador)
            if registro is not None and registro.esta_bloqueado(ahora):
                restantes = int((registro.bloqueado_hasta - ahora).total_seconds())
                return (
                    f"Identificador bloqueado por intentos fallidos. "
                    f"Reintentar en {restantes} segundos."
                )
        return None

    def _leer_estado_login_pg(
        self,
        identificador: str,
    ) -> Optional[dict]:
        """Lee el estado de login de un identificador desde PostgreSQL."""
        conn = self._pg_conn()
        if conn is None:
            return None
        try:
            with conn.cursor() as cur:
                cur.execute(
                    """
                    SELECT intentos_fallidos, bloqueado_hasta, ultimo_intento
                    FROM seguridad_login_estado
                    WHERE identificador = %s
                    """,
                    (identificador,),
                )
                row = cur.fetchone()
            if row is None:
                return None
            return {
                "intentos_fallidos": row[0],
                "bloqueado_hasta": row[1],
                "ultimo_intento": row[2],
            }
        except Exception:
            return None
        finally:
            conn.close()

    # ── Rate limiting ──────────────────────────────────────────────────

    def registrar_login_exitoso(
        self,
        identificador: str,
        ip: str,
        ahora: datetime,
    ) -> None:
        """Registra un login exitoso y resetea el contador de fallos."""
        with self._lock:
            registro = self._intentos_login.get(identificador)
            if registro is not None:
                registro.registrar_exito()
            self.registrar_evento(
                tipo="LOGIN_EXITOSO",
                actor_id=identificador,
                ip=ip,
                endpoint="/auth/login",
                detalle="Login exitoso",
            )

        # Persistir reset de intentos en PostgreSQL
        conn = self._pg_conn()
        if conn is not None:
            try:
                with conn.cursor() as cur:
                    cur.execute(
                        """
                        INSERT INTO seguridad_login_estado
                            (identificador, intentos_fallidos, bloqueado_hasta, ultimo_intento, actualizado_en)
                        VALUES (%s, 0, NULL, %s, %s)
                        ON CONFLICT (identificador) DO UPDATE
                            SET intentos_fallidos = 0,
                                bloqueado_hasta = NULL,
                                ultimo_intento = EXCLUDED.ultimo_intento,
                                actualizado_en = EXCLUDED.actualizado_en
                        """,
                        (identificador, ahora, ahora),
                    )
                conn.commit()
            except Exception:
                conn.rollback()
            finally:
                conn.close()

    def registrar_login_fallido(
        self,
        identificador: str,
        ip: str,
        ahora: datetime,
        umbral: int = 5,
        ventana_bloqueo_min: int = 15,
    ) -> str:
        """
        Registra un intento de login fallido.

        Retorna un mensaje indicando si el identificador quedó bloqueado.
        """
        with self._lock:
            if identificador not in self._intentos_login:
                self._intentos_login[identificador] = RegistroIntentosLogin(
                    identificador=identificador,
                )
            registro = self._intentos_login[identificador]
            registro.registrar_intento_fallido(ahora, umbral=umbral, ventana_bloqueo_min=ventana_bloqueo_min)
            mensaje = f"Intento fallido #{registro.intentos_fallidos}"
            if registro.esta_bloqueado(ahora):
                restantes = int((registro.bloqueado_hasta - ahora).total_seconds())
                mensaje += f". Bloqueado por {restantes} segundos."
            self.registrar_evento(
                tipo="LOGIN_FALLIDO",
                actor_id=identificador,
                ip=ip,
                endpoint="/auth/login",
                detalle=mensaje,
            )

        # Persistir estado de login en PostgreSQL
        registro = self._intentos_login.get(identificador)
        if registro is not None:
            self._persistir_estado_login_pg(
                identificador=identificador,
                intentos_fallidos=registro.intentos_fallidos,
                bloqueado_hasta=registro.bloqueado_hasta,
                ultimo_intento=registro.ultimo_intento or ahora,
            )

        return mensaje

    def _persistir_estado_login_pg(
        self,
        identificador: str,
        intentos_fallidos: int,
        bloqueado_hasta: Optional[datetime],
        ultimo_intento: datetime,
    ) -> None:
        """Persiste el estado de login en PostgreSQL."""
        conn = self._pg_conn()
        if conn is None:
            return
        try:
            with conn.cursor() as cur:
                cur.execute(
                    """
                    INSERT INTO seguridad_login_estado
                        (identificador, intentos_fallidos, bloqueado_hasta, ultimo_intento, actualizado_en)
                    VALUES (%s, %s, %s, %s, %s)
                    ON CONFLICT (identificador) DO UPDATE
                        SET intentos_fallidos = EXCLUDED.intentos_fallidos,
                            bloqueado_hasta = EXCLUDED.bloqueado_hasta,
                            ultimo_intento = EXCLUDED.ultimo_intento,
                            actualizado_en = EXCLUDED.actualizado_en
                    """,
                    (
                        identificador,
                        intentos_fallidos,
                        bloqueado_hasta,
                        ultimo_intento,
                        ultimo_intento,
                    ),
                )
            conn.commit()
        except Exception:
            conn.rollback()
        finally:
            conn.close()

    # ── Rate limiting ──────────────────────────────────────────────────

    def verificar_rate_limit(
        self,
        ip: str,
        endpoint: str,
        ahora_ts: float,
        ventana_seg: int = 60,
        max_peticiones: int = 100,
    ) -> bool:
        """
        Verifica si una petición está dentro del límite de rate.

        Retorna True si se permite, False si excede el límite.
        """
        ventana_inicio = int(ahora_ts // ventana_seg) * ventana_seg
        conn = self._pg_conn()
        if conn is not None:
            try:
                with conn.cursor() as cur:
                    cur.execute(
                        """
                        INSERT INTO seguridad_rate_limit
                            (ip, endpoint, ventana_inicio, contador, actualizado_en)
                        VALUES (%s, %s, to_timestamp(%s), 1, NOW())
                        ON CONFLICT (ip, endpoint, ventana_inicio)
                        DO UPDATE SET
                            contador = seguridad_rate_limit.contador + 1,
                            actualizado_en = NOW()
                        RETURNING contador
                        """,
                        (ip, endpoint, ventana_inicio),
                    )
                    fila = cur.fetchone()
                    contador = fila[0] if fila else 1
                    cur.execute(
                        "DELETE FROM seguridad_rate_limit "
                        "WHERE ventana_inicio < to_timestamp(%s) - interval '1 day'",
                        (ventana_inicio,),
                    )
                conn.commit()
                return contador <= max_peticiones
            except Exception:
                try:
                    conn.rollback()
                except Exception:
                    pass
            finally:
                conn.close()

        # Respaldo en memoria si PostgreSQL no está disponible.
        clave = (ip, endpoint)
        with self._lock:
            if clave not in self._rate_limit:
                self._rate_limit[clave] = RegistroRateLimit(ip=ip, endpoint=endpoint)
            registro = self._rate_limit[clave]
            return registro.registrar(ahora_ts, ventana_seg=ventana_seg, max_peticiones=max_peticiones)

    # ── Eventos de seguridad ───────────────────────────────────────────

    def registrar_evento(
        self,
        tipo: str,
        ip: str,
        endpoint: str,
        detalle: str,
        actor_id: Optional[str] = None,
        ahora: Optional[datetime] = None,
    ) -> EventoSeguridad:
        """Registra un evento de seguridad en el ledger inmutable.

        Persiste en PostgreSQL (fuente de verdad para auditoría jurídica)
        y mantiene una copia en memoria para lecturas rápidas.
        """
        if ahora is None:
            ahora = datetime.now(timezone.utc)
        with self._lock:
            self._contador_eventos += 1
            evento = EventoSeguridad(
                evento_id=f"SEG-{self._contador_eventos:06d}",
                timestamp=ahora,
                tipo=tipo,
                actor_id=actor_id,
                ip=ip,
                endpoint=endpoint,
                detalle=detalle,
            )
            self._eventos.append(evento)

        # Persistencia en PostgreSQL (fuera del lock para no bloquear)
        conn = self._pg_conn()
        if conn is not None:
            try:
                with conn.cursor() as cur:
                    cur.execute(
                        """
                        INSERT INTO seguridad_eventos
                            (evento_id, timestamp, tipo, actor_id, ip, endpoint, detalle)
                        VALUES (%s, %s, %s, %s, %s, %s, %s)
                        """,
                        (
                            evento.evento_id,
                            evento.timestamp,
                            evento.tipo,
                            evento.actor_id,
                            evento.ip,
                            evento.endpoint,
                            evento.detalle,
                        ),
                    )
                conn.commit()
            except Exception:
                conn.rollback()
            finally:
                conn.close()

        return evento

    def listar_eventos(self, limite: int = 100) -> tuple[EventoSeguridad, ...]:
        """Retorna los últimos eventos de seguridad."""
        with self._lock:
            return tuple(self._eventos[-limite:])

    def obtener_estado_login(
        self,
        identificador: str,
        ahora: datetime,
    ) -> dict:
        """Retorna el estado actual de intentos de login para un identificador.

        Lee de PostgreSQL (fuente de verdad) con caché en memoria como
        fallback.
        """
        # Leer de PostgreSQL primero
        estado_pg = self._leer_estado_login_pg(identificador)
        if estado_pg is not None:
            bloqueado_hasta = estado_pg.get("bloqueado_hasta")
            intentos = estado_pg.get("intentos_fallidos", 0)
            bloqueado = (
                bloqueado_hasta is not None
                and ahora < bloqueado_hasta
            )
            segundos = int((bloqueado_hasta - ahora).total_seconds()) if (
                bloqueado_hasta is not None
                and ahora < bloqueado_hasta
            ) else 0
            return {
                "identificador": identificador,
                "intentos_fallidos": intentos,
                "bloqueado": bloqueado,
                "segundos_restantes": segundos,
            }

        # Caché en memoria como fallback
        with self._lock:
            registro = self._intentos_login.get(identificador)
            if registro is None:
                return {
                    "identificador": identificador,
                    "intentos_fallidos": 0,
                    "bloqueado": False,
                    "segundos_restantes": 0,
                }
            return {
                "identificador": identificador,
                "intentos_fallidos": registro.intentos_fallidos,
                "bloqueado": registro.esta_bloqueado(ahora),
                "segundos_restantes": int(
                    (registro.bloqueado_hasta - ahora).total_seconds()
                ) if registro.bloqueado_hasta and ahora < registro.bloqueado_hasta else 0,
            }


# Instancia singleton para uso en la API
gestor_seguridad = GestorSeguridadOperativa()


class MiddlewareRateLimit:
    """
    Middleware ASGI para rate limiting por IP y endpoint.

    Uso:
        app = MiddlewareRateLimit(app, gestor_seguridad=gestor_seguridad)
    """

    def __init__(
        self,
        app,
        gestor_seguridad: GestorSeguridadOperativa,
        ventana_seg: int = 60,
        max_peticiones: int = 100,
    ) -> None:
        self.app = app
        self.gestor = gestor_seguridad
        self.ventana_seg = ventana_seg
        self.max_peticiones = max_peticiones

    async def __call__(self, scope, receive, send):
        if scope["type"] != "http":
            await self.app(scope, receive, send)
            return

        # Obtener IP del cliente
        client = scope.get("client")
        ip = client[0] if client else "desconocida"
        endpoint = scope.get("path", "/")

        ahora_ts = time.time()
        if not self.gestor.verificar_rate_limit(
            ip=ip,
            endpoint=endpoint,
            ahora_ts=ahora_ts,
            ventana_seg=self.ventana_seg,
            max_peticiones=self.max_peticiones,
        ):
            from starlette.responses import JSONResponse

            respuesta = JSONResponse(
                status_code=429,
                content={"detail": "Demasiadas peticiones. Intente de nuevo más tarde."},
            )
            await respuesta(scope, receive, send)
            self.gestor.registrar_evento(
                tipo="RATE_LIMIT",
                ip=ip,
                endpoint=endpoint,
                detalle="Rate limit excedido",
            )
            return

        await self.app(scope, receive, send)
