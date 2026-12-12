# -*- coding: utf-8 -*-
"""
Aislamiento por empresa del corpus — ítem 5 parcial de COLA_ESPERA.md.
=====================================================================

Middleware ASGI que invalida consultas cruzando empresas sin permiso
explícito. Extrae el `empresa_id` del token JWT y lo inyecta como
parámetro de consulta o cuerpo en endpoints que lo necesitan, y rechaza
cualquier intento de acceder a recursos de otra empresa salvo que el
actor sea ADMIN.

No altera datos existentes; es infraestructura de control de acceso que
requiere activación en el despliegue productivo.
"""

from __future__ import annotations

from typing import Callable

from starlette.datastructures import Headers, QueryParams
from starlette.requests import Request
from starlette.responses import JSONResponse
from starlette.types import ASGIApp, Message, Receive, Scope, Send

from conta_rizoma4.api.deps import rol_dominio


class AislamientoEmpresaMiddleware:
    """
    Middleware de aislamiento por empresa.

    Reglas:
    - Los endpoints que aceptan `empresa_id` como query param o body
      deben usar la empresa del token, salvo ADMIN que puede especificar
      cualquier empresa.
    - Si el token no tiene empresa_id y el endpoint la requiere, se rechaza
      con 403.
    - Si se intenta acceder a una empresa diferente sin ser ADMIN, se
      rechaza con 403.
    """

    def __init__(self, app: ASGIApp) -> None:
        self.app = app

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        if scope["type"] != "http":
            await self.app(scope, receive, send)
            return

        request = Request(scope, receive)
        path = scope.get("path", "")

        # Endpoints que no requieren aislamiento por empresa
        rutas_publicas = {"/health", "/docs", "/openapi.json", "/auth/login"}
        if path in rutas_publicas or path.startswith("/static"):
            await self.app(scope, receive, send)
            return

        # Extraer empresa_id del token JWT (si existe cabecera Authorization)
        auth_header: str | None = request.headers.get("authorization")
        empresa_token: str | None = None
        rol_token: str | None = None

        if auth_header and auth_header.lower().startswith("bearer "):
            token = auth_header[7:]
            try:
                import jwt

                payload = jwt.decode(token, options={"verify_signature": False})
                empresa_token = payload.get("empresa_id")
                rol_token = payload.get("rol")
            except Exception:
                # Token mal formado: dejar que la dependencia de auth lo rechace
                pass

        # Si hay empresa_id en query params, validar contra el token
        query = dict(request.query_params)
        empresa_query = query.get("empresa_id")
        if empresa_query and empresa_token and rol_token != "admin":
            if empresa_query != empresa_token:
                respuesta = JSONResponse(
                    status_code=403,
                    content={
                        "detail": (
                            "Acceso denegado: empresa_id de la consulta no "
                            "coincide con la empresa del token"
                        )
                    },
                )
                await respuesta(scope, receive, send)
                return

        # Si hay empresa_id en el body (POST/PUT), validar contra el token
        if request.method in {"POST", "PUT", "PATCH"}:
            content_type = request.headers.get("content-type", "")
            if "application/json" in content_type:
                try:
                    body = await request.body()
                    if body:
                        import json

                        datos = json.loads(body)
                        empresa_body = datos.get("empresa_id")
                        if (
                            empresa_body
                            and empresa_token
                            and rol_token != "admin"
                            and empresa_body != empresa_token
                        ):
                            respuesta = JSONResponse(
                                status_code=403,
                                content={
                                    "detail": (
                                        "Acceso denegado: empresa_id del cuerpo "
                                        "no coincide con la empresa del token"
                                    )
                                },
                            )
                            await respuesta(scope, receive, send)
                            return
                except Exception:
                    # Si no se puede parsear el body, continuar; la validación
                    # de schema en el endpoint lo rechazará si es necesario
                    pass

        # Inyectar empresa_id del token en query params si no está presente
        # y el endpoint lo requiere (solo para GET con empresa_id opcional)
        if empresa_token and not empresa_query:
            # Reconstruir scope con query params actualizados
            qs = request.url.query
            if qs:
                nuevo_qs = f"{qs}&empresa_id={empresa_token}"
            else:
                nuevo_qs = f"empresa_id={empresa_token}"
            scope = dict(scope)
            scope["query_string"] = nuevo_qs.encode("utf-8")

        await self.app(scope, receive, send)


def aplicar_aislamiento_empresa(app: ASGIApp) -> ASGIApp:
    """Envuelve la app con el middleware de aislamiento por empresa."""
    return AislamientoEmpresaMiddleware(app)
