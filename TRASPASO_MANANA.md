# TRASPASO_MANANA — CONTA-RIZOMA4

Fecha: 02/12/2026.
Proyecto: `/home/ruben/MyProyecto/conta-rizoma4`.
Ámbito: contabilidad PGC (115 actos / 14 grupos), asientos con estados BORRADOR → VISADO → APROBADO → RIZOMIZADO / EN_CUARENTENA, integración con attestia como proveedor de firma, JWT, puerto 8004, tablas dominio_evento/empresa_casos_rizoma4/asiento_contable/linea_asiento.

---

## Estado actual

### Qué se hizo hoy

1. **Suite de integración verde**

   - 371 tests unitarios passed.
   - 185 tests de integración passed.
   - Total: 0 fallos.

2. **Visado de asiento requiere attestia (eliminada degradación graceful)**

   - `conta_rizoma4/api/routers/asientos.py`: al visar (`POST /asientos/{indice}/visar`), `AttestiaClient().firmar(...)` es obligatorio. Si attestia no responde, HTTP 503 y el asiento **no** pasa a VISADO (antes `firma_hex = None` y el asiento pasaba igual).

3. **Columna `firma_hex` en `asiento_contable`**

   - `migrations/007_firma_habilitacion_attestia.sql` (nueva): añade `firma_hex VARCHAR(128)` e índice. Aplicada a DB test.
   - `conta_rizoma4/api/schemas.py`: `AsientoOut` expone `firma_hex` y `operario_visador`.
   - `conta_rizoma4/partida_doble/repositorio.py`: `obtener()` incluye `operario_visador` y `firma_hex`.

4. **Datos PGC sintéticos para tests**

   - `tests/testdata/pgc_sintetico.sql`: `generate_series(1, 906)` (906 cuentas totales) + cuenta id 906 con descripción `"9. HEADER SINTÉTICO"` (filtrable como header de sección), de modo que queden 905 cuentas válidas (coherente con `test_economico_contabilidad.py` y `test_seed_pgc.py`).

5. **JWT y puertos**

   - `conta_rizoma4/auth.py`: autenticación JWT con `CONTA_JWT_SECRET`; login con email/password devuelve `access_token`.
   - Puerto: **8004** (reasignado desde 8001 para resolver conflicto con rizoma4 y JV-VECTOR).
   - Tablas `dominio_evento`, `empresa_casos_rizoma4`, `asiento_contable`, `linea_asiento` creadas en PostgreSQL.

6. **Filtro de parámetros de acto**

   - `conta_rizoma4/api/routers/asientos.py`: al crear un asiento, los parámetros se filtran según la firma de cada acto (solo los que acepta), evitando errores 400/500 por parámetros inesperados.

### Estado de los tests

```
conta-rizoma4:
  suite completa (unit)          -> 371 passed
  -m integration                   -> 185 passed
  Total: 0 fallos.
```

## Archivos creados hoy (conta-rizoma4)

- `migrations/007_firma_habilitacion_attestia.sql` — columna `firma_hex` en `asiento_contable`.
- `scripts/ddl_dominio_evento.sql` — tabla `dominio_evento`.
- `scripts/ddl_numeracion.sql` — tabla numeración asientos.

## Archivos modificados hoy (conta-rizoma4)

- `conta_rizoma4/api/routers/asientos.py` — visado requiere attestia (HTTP 503 si no responde); guarda `firma_hex`; filtro de parámetros de acto por firma.
- `conta_rizoma4/api/schemas.py` — `AsientoOut` añade `firma_hex` y `operario_visador`.
- `conta_rizoma4/partida_doble/repositorio.py` — `obtener()` selecciona `operario_visador` y `firma_hex`.
- `tests/testdata/pgc_sintetico.sql` — 906 cuentas totales + 1 header de sección → 905 válidas.
- `conta_rizoma4/auth.py` — JWT con `CONTA_JWT_SECRET`.
- `Dockerfile` — imagen Docker para despliegue.

## Qué falta por hacer (siguientes pasos)

1. **Verificar que attestia está disponible** en `http://localhost:8002` (o configurar `ATTESTIA_URL`) antes de visar asientos en producción.
2. **Generar claves en attestia** (`POST /claves`) antes de que el visado de cuenta-rizoma4 pueda firmar.
3. **Probar flujo E2E real**: conta-rizoma4 visado con attestia → rizoma4 rizomiza → asiento pasa a `RIZOMIZADO` (no `EN_CUARENTENA`).
4. **Cerrar brechas listadas en `PLAN_CIERRE_BRECHAS.md`** (fases 2, 3, 4, 5, 7 activas; fases 1 y 6 en `COLA_ESPERA_2.md`).
5. **Consolidar normativa** (`COLA_ESPERA.md`: INCIVSA, PGC-PYMES, fiscalidad).
6. **Desplegar con Docker Compose**: `docker compose up -d` (conta-rizoma4 en puerto 8004, detrás de nginx TLS en 443).

## Comandos para verificar el estado mañana

```bash
cd /home/ruben/MyProyecto/conta-rizoma4
source .venv/bin/activate
export CONTA_PG_URL='postgresql://test@/test?host=/tmp/opencode/pgtest-conta/sock&port=55432'
export PYTHONPATH=/home/ruben/MyProyecto/rizoma4:/home/ruben/MyProyecto/conta-rizoma4

# Suite completa (sin PostgreSQL real)
python -m pytest -q
# esperado: 371 passed, 185 deselected

# Suite de integración (requiere PostgreSQL aislado en /tmp/opencode/pgtest-conta)
python -m pytest -m integration -q
# esperado: 185 passed, 371 deselected

# Suite centrada en PGC / visado
python -m pytest tests/test_seed_pgc.py tests/test_economico_contabilidad.py -q
# esperado: passed

# Verificar login JWT
curl -X POST http://localhost:8004/auth/login \
  -H "Content-Type: application/json" \
  -d '{"email":"e2e@suite.test","password":"e2e1234"}'
```

## Notas

- conta-rizoma4 depende de rizoma4 (PYTHONPATH debe incluir ambos).
- PostgreSQL aislado para tests: datos en `/tmp/opencode/pgtest-conta/data`, socket en `/tmp/opencode/pgtest-conta/sock`, puerto 55432, rol `test`, DB `test`, auth=trust.
- Puerto: **8004** (reasignado desde 8001 para evitar conflicto con rizoma4 8001, attestia 8002, JV-VECTOR 8003).
- Los secretos nunca se escriben en código ni en registros de eventos.

## Siguiente paso concreto (mañana)

1. Levantar attestia en `http://localhost:8002` y generar claves (`POST /claves`).
2. Visar un asiento en conta-rizoma4 y confirmar `firma_hex` no nulo.
3. Que rizoma4 rizomice ese asiento y confirme `RIZOMIZADO` (no `EN_CUARENTENA`).
