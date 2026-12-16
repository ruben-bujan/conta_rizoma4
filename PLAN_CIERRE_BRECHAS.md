# PLAN_CIERRE_BRECHAS — CONTA-RIZOMA4

Fases pendientes de cierre para despliegue productivo.

## FASE 1 — COMPLETADA (COLA_ESPERA_2.md)
- Arquetipos, casos de uso, entidades, parsers sectoriales para dominios no económicos (agricultura, educación, sanidad_privada, inmobiliario, hostelería, logística, energía renovable, tecnología_saas, consultoría, turismo).
- Tests E2E: 108 tests pasando.

## FASE 2 — ACTIVA: Persistencia automática vía API externa
- `POST /api-externo/operaciones` — crea operación + asiento contable en Postgres ✅ implementado
- `GET /api-externo/operaciones` — listado ✅ implementado
- `GET /api-externo/asientos/{id}` — asiento con líneas ✅ implementado
- `GET /api-externo/estado/{id}` — estado para webhooks ✅ implementado
- `POST /api-externo/certificados` — asiento PGC automático (600/472/400) ✅ implementado
- Verificación E2E contra Postgres real: pendiente (requiere docker compose arriba)

## FASE 3 — ACTIVA: Integración attestia
- `attestia` disponible en `http://localhost:8002` (o `ATTESTIA_URL`)
- `POST /claves` en attestia para generar claves RSA-PSS antes de visado
- Visado de asientos requiere attestia obligatorio (HTTP 503 si no responde) ✅ código listo
- `firma_hex VARCHAR(512)` en migración 007 ✅ ya aplicado

## FASE 4 — ACTIVA: Correcciones de schema en migraciones
- `migrations/007_firma_habilitacion_attestia.sql`: `firma_hex VARCHAR(512)`, `alerta VARCHAR(255)`, `aprobado_por` ✅ ya aplicado
- `operario_aprobador` → `aprobado_por` en `conta_rizoma4/api/routers/asientos.py` ✅ corregido

## FASE 5 — ACTIVA: Despliegue Docker Compose
- `docker compose up -d` (conta-rizoma4 en puerto 8004, detrás de nginx TLS en 443)
- `scripts/aplicar_ddl_canonico.sh` para migraciones en arranque
- Variables de entorno requeridas: `POSTGRES_PASSWORD`, `CONTA_PG_URL`, `CONTA_JWT_SECRET`

## FASE 6 — EN COLA (COLA_ESPERA_2.md)
- Normativa consolidada (INCIVSA, PGC-PYMES, fiscalidad)

## FASE 7 — ACTIVA: Cierre de brechas
- Seguimiento de las fases 2, 3, 4, 5 activas
- Fase 1 y 6 en `COLA_ESPERA_2.md`

---
Estado: fases 2, 3, 4, 5, 7 activas. Fase 1 completada. Fase 6 en COLA_ESPERA_2.md.
Última actualización: 15/12/2026
