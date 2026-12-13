# -*- coding: utf-8 -*-
"""Cliente de conta-rizoma4 hacia attestia."""
from __future__ import annotations

import os
import requests

from gobernanza.validacion_competencia import (
    CompetenciaInsuficienteError,
    validar_competencia,
)

ATTESTIA_URL = os.environ.get("ATTESTIA_URL", "http://localhost:8002")


class AttestiaClient:
    def __init__(self, base_url: str = ATTESTIA_URL):
        self.base = base_url.rstrip("/")

    def generar_claves(self):
        return requests.post(f"{self.base}/claves").json()

    def firmar(self, datos: str):
        return requests.post(f"{self.base}/firmar", json={"datos": datos}).json()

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
        ).json()
