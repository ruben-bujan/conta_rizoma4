#!/usr/bin/env bash
set -euo pipefail

url="${1:-${CONTA_PG_URL:-}}"
if [[ -z "$url" ]]; then
  echo "ERROR: falta CONTA_PG_URL" >&2
  exit 1
fi

root="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
python_bin="${PYTHON:-python3}"

psql "$url" -v ON_ERROR_STOP=1 -f "$root/tests/testdata/pgc_sintetico.sql"

for sql in \
  ddl_auth.sql \
  ddl_partida_doble.sql \
  ddl_multi_tenant.sql \
  ddl_custodia.sql \
  ddl_numeracion.sql \
  ddl_casos_rizoma4.sql \
  ddl_config_multi.sql \
  ddl_consolidacion.sql \
  ddl_corpus_forense.sql \
  ddl_dominio_evento.sql
do
  psql "$url" -v ON_ERROR_STOP=1 -f "$root/scripts/$sql"
done

CONTA_PG_URL="$url" "$python_bin" "$root/scripts/aplicar_ddl_operativo.py"

for sql in \
  001_pgc_jerarquia_columns.sql \
  004_inmutabilidad.sql \
  002_worker_user.sql
do
  psql "$url" -v ON_ERROR_STOP=1 -f "$root/migrations/$sql"
done

echo "DDL canónico aplicado"
