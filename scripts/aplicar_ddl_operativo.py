#!/usr/bin/env python3
"""Aplica el DDL operativo (acto_economico + justificacion_interna)."""
from __future__ import annotations

import os
import sys
from pathlib import Path

import psycopg


def main() -> int:
    url = os.environ.get("CONTA_PG_URL", "")
    if not url:
        print("ERROR: falta CONTA_PG_URL", file=sys.stderr)
        return 1
    ddl_path = Path(__file__).parent / "ddl_operativo.sql"
    ddl = ddl_path.read_text(encoding="utf-8")
    with psycopg.connect(url) as conn:
        with conn.cursor() as cur:
            cur.execute(ddl)
        conn.commit()
    print("DDL operativo aplicado correctamente.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
