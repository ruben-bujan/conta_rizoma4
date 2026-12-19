# -*- coding: utf-8 -*-
"""
Métricas Prometheus expuestas vía HTTP para los workers de outbox.

Provee:
  - Contadores: publicados_total, errores_total, lotes_total
  - Servidor HTTP simple en /metrics (formato Prometheus)
  - Ejecución en hilo separado para no bloquear el worker principal

Uso en un worker:
    from conta_rizoma4.infra.prometheus_metrics import metricas
    metricas.incrementar("publicados")
    metricas.iniciar_servidor_http(puerto=9090)
"""

from __future__ import annotations

import http.server
import json
import logging
import os
import threading
from typing import Any

logger = logging.getLogger(__name__)


class ContadorMetricas:
    """Contadores thread-safe para métricas Prometheus."""

    def __init__(self) -> None:
        self._lock = threading.Lock()
        self._valores: dict[str, int] = {}

    def incrementar(self, nombre: str, valor: int = 1) -> None:
        with self._lock:
            self._valores[nombre] = self._valores.get(nombre, 0) + valor

    def obtener(self, nombre: str) -> int:
        with self._lock:
            return self._valores.get(nombre, 0)

    def obtener_todos(self) -> dict[str, int]:
        with self._lock:
            return dict(self._valores)


# Instancia singleton
metricas = ContadorMetricas()


def exponer_prometheus() -> str:
    """Devuelve las métricas en formato de texto Prometheus."""
    valores = metricas.obtener_todos()
    lineas = [
        "# HELP outbox_publicados_total Total de eventos publicados",
        "# TYPE outbox_publicados_total counter",
        f"outbox_publicados_total {valores.get('publicados', 0)}",
        "# HELP outbox_errores_total Total de errores de publicación",
        "# TYPE outbox_errores_total counter",
        f"outbox_errores_total {valores.get('errores', 0)}",
        "# HELP outbox_lotes_total Total de lotes procesados",
        "# TYPE outbox_lotes_total counter",
        f"outbox_lotes_total {valores.get('lotes', 0)}",
    ]
    return "\n".join(lineas) + "\n"


class MetricsHandler(http.server.BaseHTTPRequestHandler):
    """Handler HTTP que expone /metrics en formato Prometheus."""

    def do_GET(self) -> None:
        if self.path == "/metrics":
            cuerpo = exponer_prometheus().encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "text/plain; version=0.0.4; charset=utf-8")
            self.send_header("Content-Length", str(len(cuerpo)))
            self.end_headers()
            self.wfile.write(cuerpo)
        else:
            self.send_response(404)
            self.end_headers()

    def log_message(self, fmt: str, *args: Any) -> None:
        """Silenciar logs del servidor HTTP de métricas."""
        pass


class MetricsServer:
    """Servidor HTTP que expone métricas Prometheus en un hilo separado."""

    def __init__(self, puerto: int = 9090, host: str = "0.0.0.0"):
        self.puerto = puerto
        self.host = host
        self._servidor: http.server.HTTPServer | None = None
        self._hilo: threading.Thread | None = None

    def iniciar(self) -> None:
        """Inicia el servidor HTTP en un hilo separado (no bloqueante)."""
        self._servidor = http.server.HTTPServer((self.host, self.puerto), MetricsHandler)
        self._hilo = threading.Thread(target=self._servidor.serve_forever, daemon=True)
        self._hilo.start()
        logger.info("Servidor de métricas Prometheus escuchando en %s:%d/metrics", self.host, self.puerto)

    def detener(self) -> None:
        """Detiene el servidor HTTP."""
        if self._servidor:
            self._servidor.shutdown()
            self._servidor = None
        if self._hilo:
            self._hilo.join(timeout=5)


# Instancia singleton (puerto por defecto 9090, configurable por variable de entorno)
servidor_metricas = MetricsServer(
    puerto=int(os.environ.get("METRICS_PORT", "9090")),
    host=os.environ.get("METRICS_HOST", "0.0.0.0"),
)
