# TRASPASO_MANANA — CONTA-RIZOMA4

Fecha: 01/12/2026.
Proyecto: `/home/ruben/MyProyecto/conta-rizoma4`.
Ámbito: contabilidad PGC (115 actos / 14 grupos), asientos con estados BORRADOR → VISADO → APROBADO → RIZOMIZADO / EN_CUARENTENA, integración con attestia como proveedor de objetos habilitados para rizoma4.

## Estado de la sesión actual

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

### Estado de los tests

```
conta-rizoma4:
  suite completa (unit)          -> 371 passed
  -m integration                   -> 185 passed
```

## Archivos creados hoy (conta-rizoma4)

- `migrations/007_firma_habilitacion_attestia.sql` — columna `firma_hex` en `asiento_contable`.

## Archivos modificados hoy (conta-rizoma4)

- `conta_rizoma4/api/routers/asientos.py` — visado requiere attestia (HTTP 503 si no responde); guarda `firma_hex`.
- `conta_rizoma4/api/schemas.py` — `AsientoOut` añade `firma_hex` y `operario_visador`.
- `conta_rizoma4/partida_doble/repositorio.py` — `obtener()` selecciona `operario_visador` y `firma_hex`.
- `tests/testdata/pgc_sintetico.sql` — 906 cuentas totales + 1 header de sección → 905 válidas.

## Qué falta por hacer (siguientes pasos)

1. **Verificar que attestia está disponible** en `http://localhost:8002` (o configurar `ATTESTIA_URL`) antes de visar asientos en producción.
2. **Generar claves en attestia** (`POST /claves`) antes de que el visado de cuenta-rizoma4 pueda firmar.
3. **Probar flujo E2E real**: conta-rizoma4 visado con attestia → rizoma4 rizomiza → asiento pasa a `RIZOMIZADO` (no `EN_CUARENTENA`).
4. **Cerrar brechas listadas en `PLAN_CIERRE_BRECHAS.md`** (fases 2, 3, 4, 5, 7 activas; fases 1 y 6 en `COLA_ESPERA_2.md`).
5. **Consolidar normativa** (`COLA_ESPERA.md`: INCIVSA, PGC-PYMES, fiscalidad).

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
```

## Notas

- conta-rizoma4 depende de rizoma4 (PYTHONPATH debe incluir ambos).
- PostgreSQL aislado para tests: datos en `/tmp/opencode/pgtest-conta/data`, socket en `/tmp/opencode/pgtest-conta/sock`, puerto 55432, rol `test`, DB `test`, auth=trust.
- Conflicto de puerto 8001: rizoma4, JV-VECTOR y conta-rizoma4 lo asumen todos. Reasignar antes del despliegue productivo.
- Los secretos nunca se escriben en código ni en registros de eventos.

## Siguiente paso concreto (mañana)

1. Levantar attestia en `http://localhost:8002` y generar claves (`POST /claves`).
2. Visar un asiento en conta-rizoma4 y confirmar `firma_hex` no nulo.
3. Que rizoma4 rizomice ese asiento y confirme `RIZOMIZADO` (no `EN_CUARENTENA`).
