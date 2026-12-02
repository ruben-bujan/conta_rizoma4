# -*- coding: utf-8 -*-
"""Cliente HTTP de CONTA hacia la API de RIZOMA4.

Re-exporta el cliente unificado de rizoma4 para evitar duplicación de código.
El cliente se busca en múltiples ubicaciones para funcionar tanto en
desarrollo local como dentro de contenedores Docker.
"""
from __future__ import annotations

import importlib
import os
import sys
from typing import Any, Optional

# Estrategia de búsqueda del cliente unificado de rizoma4:
# 1. Variable de entorno RIZOMA4_CLIENT_DIR
# 2. Ruta relativa al archivo (desarrollo local)
# 3. /app/rizoma4 (volumen montado en Docker)
_RIZOMA4_CLIENT_DIR = os.environ.get("RIZOMA4_CLIENT_DIR")
if not _RIZOMA4_CLIENT_DIR:
    _candidates = [
        os.path.abspath(
            os.path.join(os.path.dirname(__file__), os.pardir, os.pardir, os.pardir, os.pardir, "rizoma4")
        ),
        "/app/rizoma4",
    ]
    for _cand in _candidates:
        if os.path.isdir(_cand):
            _RIZOMA4_CLIENT_DIR = _cand
            break
    else:
        _RIZOMA4_CLIENT_DIR = _candidates[0]

if _RIZOMA4_CLIENT_DIR not in sys.path:
    sys.path.insert(0, _RIZOMA4_CLIENT_DIR)

from cliente.client import Rizoma4Client as _Rizoma4Client
from cliente.client import Rizoma4Error


class ClienteRizoma4(_Rizoma4Client):
    """Wrapper para retrocompatibilidad con conta-rizoma4.

    Usa el puerto 8001 por defecto (puerto real de rizoma4).
    """

    def __init__(
        self,
        base_url: str = "http://localhost:8001",
        token: Optional[str] = None,
        timeout: float = 15.0,
    ):
        super().__init__(base_url=base_url, token=token, timeout=timeout)


# Alias para importes existentes
Rizoma4Client = ClienteRizoma4

__all__ = ["ClienteRizoma4", "Rizoma4Client", "Rizoma4Error"]
