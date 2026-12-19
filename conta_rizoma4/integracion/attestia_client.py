# -*- coding: utf-8 -*-
"""Cliente de conta-rizoma4 hacia attestia."""
from __future__ import annotations

import os
import time

import jwt
import requests

from gobernanza.validacion_competencia import (
    CompetenciaInsuficienteError,
    validar_competencia,
)

ATTESTIA_URL = os.environ.get("ATTESTIA_URL", "http://localhost:8002")


def _service_token() -> str:
    """Token de servicio para attestia (mismo SUITE_JWT_SECRET)."""
    secret = os.environ.get("SUITE_JWT_SECRET") or os.environ.get("CONTA_JWT_SECRET")
    if not secret:
        return ""
    now = int(time.time())
    payload = {
        "sub": "servicio-conta-rizoma4",
        "actor_id": "servicio-conta-rizoma4",
        "rol": "servicio",
        "empresa_id": "suite",
        "iat": now,
        "exp": now + 300,
    }
    return jwt.encode(payload, secret, algorithm="HS256")


class AttestiaClient:
    def __init__(self, base_url: str = ATTESTIA_URL):
        self.base = base_url.rstrip("/")

    def _headers(self) -> dict:
        token = _service_token()
        return {"Authorization": f"Bearer {token}"} if token else {}

    def generar_claves(self):
        return requests.post(f"{self.base}/claves", headers=self._headers()).json()

    def firmar(self, datos: str):
        return requests.post(
            f"{self.base}/firmar", json={"datos": datos}, headers=self._headers()
        ).json()

    def firmar_con_competencia(
        self,
        datos: str,
        rol_operario: str | None,
        operacion: str = "FIRMA_ATTESTIA",
        alcance: str | None = None,
    ):
        """Firma en attestia solo si el operario tiene competencia para `operacion`.

        Valida la competencia contra la matriz aprobada
        (`gobernanza/acta_aprobacion_matriz_competencias.md`) antes de delegar
        en attestia. Lanza `CompetenciaInsuficienteError` si el operario no
        está habilitado, sin llamar a attestia.
        """
        validar_competencia(rol_operario, operacion, alcance)
        return self.firmar(datos)

    def verificar(self, datos: str, firma_hex: str):
        return requests.post(
            f"{self.base}/verificar",
            json={"datos": datos, "firma_hex": firma_hex},
            headers=self._headers(),
        ).json()
