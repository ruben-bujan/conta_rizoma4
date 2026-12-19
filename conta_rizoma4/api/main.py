# -*- coding: utf-8 -*-
"""API HTTP de conta-rizoma4.

Expone los endpoints que rizoma4 (o cualquier cliente) necesita para
leer/escribir asientos y verificar la cadena hash.

Arranque:
    uvicorn conta_rizoma4.api.main:app --port 8004

Endpoints:
    GET  /health                        — health check
    GET  /empresas                      — listado de empresas (de la config)
    GET  /empresas/{empresa_id}         — detalle de una empresa
    GET  /asientos?empresa_id=...       — listado de asientos
    GET  /asientos/{indice}?empresa_id= — obtener un asiento
    POST /asientos                      — crear asiento (desde acto)
    POST /verificar                     — verificar cadena hash
"""
from __future__ import annotations

import os
from datetime import datetime, timezone

from fastapi import FastAPI
from fastapi.responses import PlainTextResponse
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware

from ..infra.prometheus_metrics import exponer_prometheus

from ..config import get_config
from ..dominio.servicios.seguridad_operativa import (
    gestor_seguridad,
    MiddlewareRateLimit,
)
from .routers import (
    asientos, empresas, verificar, leases, obras, operarios, documentos, auth,
    corpus_forense, configuracion as config, construccion, iae, partidas,
    mediciones, certificados, subcontratas, establecimientos, pedidos,
    albaranes, fletes, transporte_base, operativo_sectorial, ciencia,
    clinico, fiabilidad, informatica, juridico, ganaderia, energia,
    industria_quimica, industria_metales, otras_manufactureras, finanzas,
    otros_servicios, proyecto, organizacion, clasificacion,
    medicion_parametrizada, informes_comparativos, api_externo,
    agricultura, educacion, sanidad_privada, inmobiliario, hosteleria,
    logistica, energia_renovable, tecnologia_saas, consultoria, turismo,
)


app = FastAPI(
    title="conta-rizoma4 API",
    description=(
        "API de contabilidad doctrinal sobre el PGC. "
        "115 actos, partida doble, hash chain."
    ),
    version="0.9.0",
)

# Middleware de rate limiting global por IP y endpoint (ítem 5 carencia D)
app.add_middleware(
    MiddlewareRateLimit,
    gestor_seguridad=gestor_seguridad,
    ventana_seg=60,
    max_peticiones=100,
)

# El frontend servido por esta misma API no requiere CORS. Los clientes
# externos deben declarar orígenes concretos; no hay comodín por defecto.
_cors_origins = [
    origen.strip()
    for origen in os.environ.get("CONTA_API_CORS_ORIGINS", "").split(",")
    if origen.strip()
]
app.add_middleware(
    CORSMiddleware,
    allow_origins=_cors_origins,
    allow_credentials=False,
    allow_methods=["GET", "POST", "DELETE"],
    allow_headers=["Authorization", "Content-Type"],
)

app.include_router(asientos.router)
app.include_router(verificar.router)
app.include_router(empresas.router)
app.include_router(auth.router)
app.include_router(corpus_forense.router)
app.include_router(leases.router)
app.include_router(obras.router)
app.include_router(construccion.router)
app.include_router(iae.router)
app.include_router(operarios.router)
app.include_router(documentos.router)
app.include_router(config.router)
app.include_router(partidas.router)
app.include_router(mediciones.router)
app.include_router(certificados.router)
app.include_router(subcontratas.router)
app.include_router(establecimientos.router)
app.include_router(pedidos.router)
app.include_router(albaranes.router)
app.include_router(transporte_base.router_vehiculos)
app.include_router(transporte_base.router_conductores)
app.include_router(transporte_base.router_rutas)
app.include_router(fletes.router)
app.include_router(operativo_sectorial.router)
app.include_router(ciencia.router_ciencia)
app.include_router(clinico.router_clinico)
app.include_router(fiabilidad.router_fiabilidad)
app.include_router(informatica.router_informatica)
app.include_router(juridico.router_juridico)
app.include_router(ganaderia.router_ganaderia)
app.include_router(energia.router_energia)
app.include_router(industria_quimica.router_industria_quimica)
app.include_router(industria_metales.router_industria_metales)
app.include_router(otras_manufactureras.router_otras_manufactureras)
app.include_router(finanzas.router_finanzas)
app.include_router(otros_servicios.router_otros_servicios)
app.include_router(proyecto.router_proyecto)
app.include_router(organizacion.router_organizacion)
app.include_router(clasificacion.router_clasificacion)
app.include_router(medicion_parametrizada.router_medicion_param)
app.include_router(informes_comparativos.router_informes)
app.include_router(api_externo.router_externo)
app.include_router(agricultura.router_agricultura)
app.include_router(educacion.router_educacion)
app.include_router(sanidad_privada.router_sanidad_privada)
app.include_router(inmobiliario.router_inmobiliario)
app.include_router(hosteleria.router_hosteleria)
app.include_router(logistica.router_logistica)
app.include_router(energia_renovable.router_energia_renovable)
app.include_router(tecnologia_saas.router_tecnologia_saas)
app.include_router(consultoria.router_consultoria)
app.include_router(turismo.router_turismo)


# Servir el frontend estático
_frontend_dir = os.path.join(os.path.dirname(__file__), "..", "frontend")
_frontend_dir = os.path.abspath(_frontend_dir)
if os.path.isdir(_frontend_dir):
    app.mount("/frontend", StaticFiles(directory=_frontend_dir), name="frontend")


@app.get("/")
def raiz():
    """Redirige al frontend."""
    from fastapi.responses import RedirectResponse
    return RedirectResponse(url="/frontend/index.html")


@app.get("/health")
def health() -> dict:
    cfg = get_config()
    return {
        "status": "ok",
        "empresas_configuradas": len(cfg.empresas),
        "moneda_grupo": cfg.moneda_grupo,
        "marco_default": cfg.marco_contable_default,
    }


@app.get("/metrics", response_class=PlainTextResponse)
def metrics() -> str:
    """Métricas en formato Prometheus para el scrape de monitoring."""
    return exponer_prometheus() + "conta_rizoma4_up 1\n"


# ── Endpoints de seguridad operativa (ítem 5 carencia D) ──────────────

@app.get("/seguridad/eventos")
def eventos_seguridad(limite: int = 100) -> dict:
    """Lista los últimos eventos de seguridad registrados."""
    eventos = gestor_seguridad.listar_eventos(limite=limite)
    return {
        "total": len(eventos),
        "eventos": [
            {
                "evento_id": e.evento_id,
                "timestamp": e.timestamp.isoformat(),
                "tipo": e.tipo,
                "actor_id": e.actor_id,
                "ip": e.ip,
                "endpoint": e.endpoint,
                "detalle": e.detalle,
            }
            for e in eventos
        ],
    }


@app.get("/seguridad/estado-login/{identificador}")
def estado_login(identificador: str) -> dict:
    """Consulta el estado de intentos de login para un identificador."""
    ahora = datetime.now(timezone.utc)
    return gestor_seguridad.obtener_estado_login(identificador, ahora)
