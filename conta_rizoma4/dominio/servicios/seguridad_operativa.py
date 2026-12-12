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

    No persiste en base de datos; es responsabilidad del despliegue
    productivo volcar los eventos a un ledger duradero.
    """

    def __init__(self) -> None:
        self._intentos_login: dict[str, RegistroIntentosLogin] = {}
        self._rate_limit: dict[tuple[str, str], RegistroRateLimit] = {}
        self._eventos: list[EventoSeguridad] = []
        self._lock = Lock()
        self._contador_eventos = 0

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
        with self._lock:
            registro = self._intentos_login.get(identificador)
            if registro is not None and registro.esta_bloqueado(ahora):
                restantes = int((registro.bloqueado_hasta - ahora).total_seconds())
                return (
                    f"Identificador bloqueado por intentos fallidos. "
                    f"Reintentar en {restantes} segundos."
                )
        return None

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
        return mensaje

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
        """Registra un evento de seguridad en el ledger inmutable."""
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
        """Retorna el estado actual de intentos de login para un identificador."""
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
