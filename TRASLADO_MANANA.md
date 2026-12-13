# TRASLADO_MANANA — CONTA-RIZOMA4 (contabilidad PGC + integración attestia)

Fecha: 02/12/2026 (actualizado 03/12/2026 tras validación E2E completa).
Proyecto: `/home/ruben/MyProyecto/conta-rizoma4/`.
Ámbito: contabilidad PGC español (115 actos / 14 grupos), asientos con estados BORRADOR → VISADO → APROBADO → RIZOMIZADO / EN_CUARENTENA, integración con attestia como proveedor de firma, JWT, puerto 8004, tablas dominio_evento/empresa_casos_rizoma4/asiento_contable/linea_asiento.

---

## Estado actual

### Qué se hizo hoy (02/12/2026)

1. **Suite de integración verde — 371 unit + 185 integration passed, 0 fallos.**
   - 371 tests unitarios passed.
   - 185 tests de integración passed.
   - Total: 0 fallos.

2. **Visado de asiento requiere attestia (eliminada degradación graceful).**
   - `conta_rizoma4/api/routers/asientos.py`: al visar (`POST /asientos/{indice}/visar`), `AttestiaClient().firmar(...)` es obligatorio. Si attestia no responde, HTTP 503 y el asiento **no** pasa a VISADO (antes `firma_hex = None` y el asiento pasaba igual).

3. **Columna `firma_hex` en `asiento_contable`.**
   - `migrations/007_firma_habilitacion_attestia.sql` (nueva): añade `firma_hex VARCHAR(128)` e índice. Aplicada a DB test.
   - `conta_rizoma4/api/schemas.py`: `AsientoOut` expone `firma_hex` y `operario_visador`.
   - `conta_rizoma4/partida_doble/repositorio.py`: `obtener()` incluye `operario_visador` y `firma_hex`.

4. **Datos PGC sintéticos para tests.**
   - `tests/testdata/pgc_sintetico.sql`: `generate_series(1, 906)` (906 cuentas totales) + cuenta id 906 con descripción `"9. HEADER SINTÉTICO"` (filtrable como header de sección), de modo que queden 905 cuentas válidas (coherente con `test_seed_pgc.py` y `test_economico_contabilidad.py`).

5. **JWT y puertos.**
   - `conta_rizoma4/auth.py`: autenticación JWT con `CONTA_JWT_SECRET`; login con email/password devuelve `access_token`.
   - Puerto: **8004** (reasignado desde 8001 para resolver conflicto con rizoma4 y JV-VECTOR).
   - Tablas `dominio_evento`, `empresa_casos_rizoma4`, `asiento_contable`, `linea_asiento` creadas en PostgreSQL.

6. **Filtro de parámetros de acto.**
   - `conta_rizoma4/api/routers/asientos.py`: al crear un asiento, los parámetros se filtran según la firma de cada acto (solo los que acepta), evitando errores 400/500 por parámetros inesperados.

### Qué se hizo hoy (03/12/2026 — validación E2E completa)

7. **Flujo E2E validado contra instancias reales.**
   - Adhesión `ADH-8d5dfe1d5a8c` en JV_VECTOR :8003 → N0 firmado en attestia :8002 (`firma_nodo_hex`) → terna `VIA_03_INACTIVIDAD_MATERIAL_FLAGRANTE` resuelta por rizoma4 :8001 vía HTTP.
   - Caso registrado en rizoma4 (`POST /casos`) y asociado a empresa `EMP-001` en conta-rizoma4.
   - Asiento índice 2 creado (BORRADOR) → visado con attestia (`POST /asientos/2/visar`, `firma_hex` guardado, VISADO) → aprobado (`POST /asientos/2/aprobar`, APROBADO) → rizomizado (`POST /asientos/2/rizomizar`, **RIZOMIZADO**, no EN_CUARENTENA).
   - `attestia /verificar` confirmó validez de `firma_hex`.

8. **Tres correcciones de schema/código aplicadas (pendiente reflejar en migraciones).**
   - `firma_hex` era `VARCHAR(64)` → ampliado a `VARCHAR(512)` (firma RSA-PSS 2048 bits ≈ 512 hex; evitó `StringDataRightTruncation` HTTP 500 al visar).
   - `POST /asientos/{i}/aprobar` referenciaba columna inexistente `operario_aprobador` (la real es `aprobado_por`) → corregido en `conta_rizoma4/api/routers/asientos.py`.
   - Faltaba columna `alerta` en `asiento_contable` → `ALTER TABLE asiento_contable ADD COLUMN alerta VARCHAR(255)` (evitó `UndefinedColumn` HTTP 500 al rizomizar).

### Estado de los tests

```
conta-rizoma4:
  suite completa (unit)          -> 371 passed, 185 deselected
  -m integration                   -> 185 passed, 371 deselected
  Total: 0 fallos
```

### Archivos creados hoy (conta-rizoma4)

- `migrations/007_firma_habilitacion_attestia.sql` — columna `firma_hex` en `asiento_contable`.
- `scripts/ddl_dominio_evento.sql` — tabla `dominio_evento`.
- `scripts/ddl_numeracion.sql` — tabla numeración asientos.

### Archivos modificados hoy (conta-rizoma4)

- `conta_rizoma4/api/routers/asientos.py` — visado requiere attestia (HTTP 503 si no responde); guarda `firma_hex`; filtro de parámetros de acto por firma.
- `conta_rizoma4/api/schemas.py` — `AsientoOut` añade `firma_hex` y `operario_visador`.
- `conta_rizoma4/partida_doble/repositorio.py` — `obtener()` selecciona `operario_visador` y `firma_hex`.
- `tests/testdata/pgc_sintetico.sql` — 906 cuentas totales + 1 header de sección → 905 válidas.
- `conta_rizoma4/auth.py` — JWT con `CONTA_JWT_SECRET`.
- `Dockerfile` — imagen Docker para despliegue.

### Qué falta por hacer (siguientes pasos)

1. **Reflejar las 3 correcciones de schema en migraciones** (`migrations/007_firma_habilitacion_attestia.sql` y DDL de despliegue) para entornos limpios: `firma_hex VARCHAR(512)`, columna `aprobado_por` (ya existe en BD), columna `alerta VARCHAR(255)`, y corregir `operario_aprobador` → `aprobado_por` en el código.
2. **Verificar que attestia está disponible** en `http://localhost:8002` (o configurar `ATTESTIA_URL`) antes de visar asientos en producción.
3. **Generar claves en attestia** (`POST /claves`) antes de que el visado de conta-rizoma4 pueda firmar.
4. **Cerrar brechas listadas en `PLAN_CIERRE_BRECHAS.md`** (fases 2, 3, 4, 5, 7 activas; fases 1 y 6 en `COLA_ESPERA_2.md`).
5. **Consolidar normativa** (`COLA_ESPERA.md`: INCIVSA, PGC-PYMES, fiscalidad).
6. **Desplegar con Docker Compose:** `docker compose up -d` (conta-rizoma4 en puerto 8004, detrás de nginx TLS en 443).

### Comandos para verificar el estado mañana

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

# Verificar login JWT
curl -X POST http://localhost:8004/auth/login \
  -H "Content-Type: application/json" \
  -d '{"email":"e2e@suite.test","password":"e2e1234"}'

# Verificar estado del asiento E2E (índice 2, EMP-001): debe ser RIZOMIZADO con firma_hex no nulo
curl -s -X GET http://localhost:8004/asientos/2 -H "Authorization: Bearer <token_conta>" | python -c "import sys,json; d=json.load(sys.stdin); print('estado:', d['estado']); print('firma_hex presente:', bool(d.get('firma_hex')))"
```

### Notas

- conta-rizoma4 depende de rizoma4 (PYTHONPATH debe incluir ambos).
- PostgreSQL aislado para tests: datos en `/tmp/opencode/pgtest-conta/data`, socket en `/tmp/opencode/pgtest-conta/sock`, puerto 55432, rol `test`, DB `test`, auth=trust.
- Puerto: **8004** (reasignado desde 8001 para evitar conflicto con rizoma4 8001, attestia 8002, JV-VECTOR 8003).
- Los secretos nunca se escriben en código ni en registros de eventos.
- Matriz de competencias aprobada en `gobernanza/matriz_competencias.md` (roles: `JEFE_CONTABILIDAD`, `SUBDIRECTOR`, `DIRECTOR`, `ADMIN`, `AUXILIAR`, `OPERARIO`).
