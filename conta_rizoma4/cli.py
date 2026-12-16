# -*- coding: utf-8 -*-
"""CLI de conta-rizoma4.

Comandos:
  sugerir       A+B+C → D (cuenta PGC) con justificación doctrinal
  justificar    Crea una JustificacionInterna (devengo, obra ejecutada)
  crear         Crea un ActoEconomico manual
  reclasificar  Resuelve una JustificacionInterna con un acto
  listar        Lista actos con filtros
  ver           Muestra un acto por índice
  verificar     Verifica la integridad de la cadena
  pendientes    Justificaciones pendientes de facturar

Uso:
  conta sugerir --doc FACTURA_EMITIDA --int JURIDICA
  conta justificar --cuenta 4308 --importe 1210.00 --concepto "Obra X" --obra OBRA-01 --por "rubén"
  conta crear --cuenta 705 --importe 1210.00 --concepto "Factura" --por "rubén"
  conta reclasificar --justificacion 9001 --por "rubén"
  conta listar [--cuenta 705] [--desde 0] [--hasta 100]
  conta ver --indice 5
  conta verificar [--desde 0] [--hasta 100]
  conta pendientes
"""
from __future__ import annotations

import argparse
import sys
from datetime import date, datetime
from decimal import Decimal, InvalidOperation
from typing import Optional

from .cli_pd import registrar_subcomandos
from .config.postgresql import PG_URL
from .operativo.mapeo_abcd import sugerir_cuenta_pgc


def _aviso_deprecated(nombre_antiguo: str, nombre_nuevo: str) -> None:
    """Aviso a stderr cuando se usa un comando del POC."""
    print(
        f"[DEPRECATED] '{nombre_antiguo}' usa el modelo antiguo. "
        f"Usa '{nombre_nuevo}' (partida doble).",
        file=sys.stderr,
    )


# ─── Utilidades ────────────────────────────────────────────────────

def _parse_importe(s: str) -> int:
    """'1210.00' → 121000 (céntimos). Nunca float."""
    try:
        d = Decimal(s)
    except InvalidOperation:
        raise argparse.ArgumentTypeError(f"importe inválido: {s!r}")
    if d < 0:
        raise argparse.ArgumentTypeError("el importe no puede ser negativo")
    return int(d * 100)


def _parse_fecha(s: str) -> date:
    """'2025-04-15' → date(2025, 4, 15)."""
    try:
        return datetime.strptime(s, "%Y-%m-%d").date()
    except ValueError:
        raise argparse.ArgumentTypeError(
            f"fecha inválida: {s!r} (formato YYYY-MM-DD)"
        )


def _fmt_eur(centimos: int) -> str:
    signo = "-" if centimos < 0 else ""
    c = abs(centimos)
    return f"{signo}{c // 100}.{c % 100:02d} EUR"


# ─── Handlers ──────────────────────────────────────────────────────

def _cmd_sugerir(args) -> int:
    s = sugerir_cuenta_pgc(
        documento_tipo=args.doc,
        interlocutor_tipo=args.int,
        actividad_nivel1=args.actividad,
    )
    print(f"Documento:       {args.doc}")
    print(f"Interlocutor:    {args.int or '(wildcard)'}")
    print(f"Actividad:       {args.actividad or '(wildcard)'}")
    print()
    print(f"Cuenta PGC:      {s.cuenta.cuenta}")
    print(f"Descripción:     {s.cuenta.descripcion}")
    print(f"Confianza:       {s.confianza:.2f}")
    print(f"Motivo:          {s.motivo}")
    if s.parrafo_pgc:
        p = s.parrafo_pgc
        print()
        print(f"Justificación doctrinal (PGC pág. {p['n_pg']}, línea {p['n_linea']}):")
        print(f"  {p['texto'][:300]}{'...' if len(p['texto']) > 300 else ''}")
    return 0


def _cmd_justificar(args) -> int:
    print(
        "[DEPRECATED] 'justificar' usa el modelo antiguo (operativo/). "
        "Usa 'pd-acto' (partida doble) en su lugar.",
        file=sys.stderr,
    )
    return 2


def _cmd_crear(args) -> int:
    print(
        "[DEPRECATED] 'crear' usa el modelo antiguo (operativo/). "
        "Usa 'pd-acto crear' (partida doble) en su lugar.",
        file=sys.stderr,
    )
    return 2


def _cmd_reclasificar(args) -> int:
    print(
        "[DEPRECATED] 'reclasificar' usa el modelo antiguo (operativo/). "
        "Usa 'pd-diario' (partida doble) en su lugar.",
        file=sys.stderr,
    )
    return 2


def _cmd_listar(args) -> int:
    print(
        "[DEPRECATED] 'listar' usa el modelo antiguo (operativo/). "
        "Usa 'pd-diario' (partida doble) en su lugar.",
        file=sys.stderr,
    )
    return 2


def _cmd_ver(args) -> int:
    print(
        "[DEPRECATED] 'ver' usa el modelo antiguo (operativo/). "
        "Usa 'pd-diario' (partida doble) en su lugar.",
        file=sys.stderr,
    )
    return 2


def _cmd_verificar(args) -> int:
    print(
        "[DEPRECATED] 'verificar' usa el modelo antiguo (operativo/). "
        "Usa 'pd-verificar' (partida doble) en su lugar.",
        file=sys.stderr,
    )
    return 2


def _cmd_pendientes(args) -> int:
    pend = justificaciones_pendientes()
    if not pend:
        print("(ninguna justificación pendiente — todo facturado)")
        return 0
    print(f"{'#':>5}  {'fecha':<10}  {'importe':>14}  concepto")
    print("-" * 80)
    for p in pend:
        print(
            f"{p['indice']:>5}  {p['fecha']!s:<10}  "
            f"{_fmt_eur(p['importe_centimos']):>14}  {p['concepto'][:45]}"
        )
    print()
    print(f"Total: {len(pend)} pendiente(s)")
    return 0


def _cmd_reset(args) -> int:
    """Comando retirado: el ledger se conserva y se corrige append-only."""
    print("reset está deshabilitado; los registros contables no se borran físicamente.")
    return 2


# ─── Parser ────────────────────────────────────────────────────────

def _construir_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        prog="conta",
        description="conta-rizoma4: contabilidad doctrinal sobre el PGC.",
    )
    sub = p.add_subparsers(dest="cmd", required=True)

    # sugerir
    sp = sub.add_parser("sugerir", help="[DEPRECATED] Usa pd-acto. Sugiere cuenta PGC")
    sp.add_argument("--doc", required=True, help="Tipo de documento (C)")
    sp.add_argument("--int", help="Tipo de interlocutor (B)", default=None)
    sp.add_argument("--actividad", help="Nivel1 (A)", default=None)
    sp.set_defaults(handler=_cmd_sugerir)

    # justificar
    sp = sub.add_parser("justificar", help="[DEPRECATED] Crea JustificacionInterna")
    sp.add_argument("--cuenta", required=True)
    sp.add_argument("--importe", required=True, type=_parse_importe)
    sp.add_argument("--concepto", required=True)
    sp.add_argument("--por", required=True, dest="por")
    sp.add_argument("--obra")
    sp.add_argument("--contrato")
    sp.add_argument("--fecha", type=_parse_fecha)
    sp.set_defaults(handler=_cmd_justificar)

    # crear
    sp = sub.add_parser("crear", help="[DEPRECATED] Usa pd-acto crear")
    sp.add_argument("--cuenta", required=True)
    sp.add_argument("--importe", required=True, type=_parse_importe)
    sp.add_argument("--concepto", required=True)
    sp.add_argument("--por", required=True, dest="por")
    sp.add_argument("--contrapartida")
    sp.add_argument("--doc")
    sp.add_argument("--ref")
    sp.add_argument("--fecha", type=_parse_fecha)
    sp.set_defaults(handler=_cmd_crear)

    # reclasificar
    sp = sub.add_parser("reclasificar", help="[DEPRECATED] Reclasifica una JustificacionInterna")
    sp.add_argument("--justificacion", type=int, required=True)
    sp.add_argument("--por", required=True, dest="por")
    sp.add_argument("--cuenta", default="430")
    sp.add_argument("--fecha", type=_parse_fecha)
    sp.set_defaults(handler=_cmd_reclasificar)

    # listar
    sp = sub.add_parser("listar", help="[DEPRECATED] Usa pd-diario")
    sp.add_argument("--desde", type=int)
    sp.add_argument("--hasta", type=int)
    sp.add_argument("--cuenta")
    sp.add_argument("--limite", type=int, default=100)
    sp.set_defaults(handler=_cmd_listar)

    # ver
    sp = sub.add_parser("ver", help="[DEPRECATED] Usa pd-diario")
    sp.add_argument("--indice", type=int, required=True)
    sp.set_defaults(handler=_cmd_ver)

    # verificar
    sp = sub.add_parser("verificar", help="[DEPRECATED] Usa pd-verificar")
    sp.add_argument("--desde", type=int)
    sp.add_argument("--hasta", type=int)
    sp.set_defaults(handler=_cmd_verificar)

    # pendientes
    sp = sub.add_parser("pendientes", help="[DEPRECATED] Justificaciones pendientes")
    sp.set_defaults(handler=_cmd_pendientes)

    # reset
    sp = sub.add_parser("reset", help="Retirado: no borra datos contables")
    sp.add_argument("--yes", action="store_true", help="Confirmar borrado")
    sp.set_defaults(handler=_cmd_reset)

    registrar_subcomandos(sub)
    return p


def main(argv: Optional[list[str]] = None) -> int:
    parser = _construir_parser()
    args = parser.parse_args(argv)
    try:
        return args.handler(args)
    except KeyboardInterrupt:
        print("\nInterrumpido.", file=sys.stderr)
        return 130
    except Exception as e:
        print(f"✗ Error: {e}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
