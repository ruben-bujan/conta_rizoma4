# Manual de desarrollo — conta-rizoma4

## 1. Arquitectura
- Hijo (conta-rizoma4): contabilidad PGC español, API FastAPI, CLI
- Padre (rizoma4): kernel epistémico, integración HTTP + parsers.contrato_dominio
- Sincronización bidireccional: patrón Outbox con RabbitMQ como bus de mensajes
  - cuenta → rizoma4: cola `rizoma4.asientos`
  - rizoma4 → cuenta: cola `cuenta.asientos`
  - Dead Letter Queues: `*.dlq` para mensajes fallidos

## 2. Instalación
Ver README.md sección Instalación. Requiere MariaDB + PostgreSQL + RabbitMQ.

## 3. Configuración
Copia `config/conta_config.json.example` → `config/conta_config.json`.
Bloques: `admin` (infra/credenciales/JWT/API/RIZOMA4) y `user` (runtime).
Visado del superior controla cambios sensibles.

### Autenticación JWT
- `CONTA_JWT_SECRET`: secreto para firmar/verificar tokens JWT.
- `POST /auth/login` con `email` y `password` devuelve `access_token` (Bearer).
- Endpoints protegidos (`POST /asientos`, `POST /asientos/{id}/visar`, etc.) requieren `Authorization: Bearer <token>`.

### Variables personalizables
Ver listado en README/config. ADMIN: MARIADB_*, CONTA_PG_*, CONTA_JWT_SECRET, CONTA_API_*, RIZOMA4_*, CONTA_RIZOMA4_PATH, CONTA_BACKEND, CONTA_CACHE_DIR, CONTA_EMPRESAS_YAML, CONTA_ENV.
USER: CONTA_API_URL, CONTA_HTTP_URL, CONTA_DEMO_OK, CONTA_SINTETICO_OK.

### Variables de integración con rizoma4
- `CONTA_RIZOMA4_URL`: URL de la API de cuenta (ej. `http://api:8004`)
- `RIZOMA4_URL`: URL de la API de rizoma4 (ej. `http://rizoma4:8001`)
- `RABBITMQ_HOST`, `RABBITMQ_PORT`, `RABBITMQ_USER`, `RABBITMQ_PASS`: configuración RabbitMQ
- `CONTA_JWT_TOKEN`, `RIZOMA4_TOKEN`: tokens de autenticación entre servicios (opcional)
- `USE_DIRECT_KERNEL`: usar kernel directo sin HTTP (1/0, default 0)
- `USAR_DLQ`: habilitar Dead Letter Queue (1/0, default 1)

## 4. Estructura de código
- conta_rizoma4/api/ — FastAPI routers
- conta_rizoma4/partida_doble/ — libros contables
- conta_rizoma4/operativo/ — actos económicos
- conta_rizoma4/contratos/ — contratos de dominio
- conta_rizoma4/corpus_forense/ — corpus forense
- conta_rizoma4/custodia/ — custodia
- conta_rizoma4/consolidacion/ — consolidación
- conta_rizoma4/infra/ — infraestructura compartida
  - bus_mensajes.py — cliente RabbitMQ, DLQ, trazado
  - schema_registry.py — registro y validación de esquemas JSON
  - tracing.py — trazado distribuido (trace_id/span_id)
  - prometheus_metrics.py — métricas Prometheus
  - tipos_evento.py — registro de tipos de evento sincronizables
- conta_rizoma4/scripts/
  - worker_publicador_outbox.py — publicador cuenta→rizoma4
  - consumidor_outbox_cuenta.py — consumidor rizoma4→cuenta
  - reconciliar_outbox.py — job de reconciliación cuenta
- rizoma4/scripts/
  - worker_publicador_outbox_inverso.py — publicador rizoma4→cuenta
  - consumidor_outbox_rizoma4.py — consumidor cuenta→rizoma4
  - reconciliar_outbox_inverso.py — job de reconciliación inversa

## 5. Tests
`pytest -m 'not integration and not slow'`. Tests de integración requieren servicios reales.

Pruebas específicas de integración:
- `tests/test_integracion_outbox_e2e.py` — pruebas E2E outbox
- `tests/test_auth_servicios.py` — pruebas de autenticación entre servicios
- `tests/test_resiliencia_carga.py` — pruebas de resiliencia y carga

## 6. Integración con rizoma4
Cliente HTTP: `conta_rizoma4/api/rizoma4_client.py`. Import Python: `parsers.contrato_dominio`.

### Patrón Outbox bidireccional

La sincronización entre conta-rizoma4 y rizoma4 utiliza el patrón Outbox:

1. **Cuenta → Rizoma4:**
   - `POST /api-externo/operaciones` y `POST /api-externo/certificados` guardan el asiento en PostgreSQL + outbox en misma transacción
   - `scripts/worker_publicador_outbox.py` lee el outbox y publica a RabbitMQ (cola `rizoma4.asientos`)
   - `rizoma4/scripts/consumidor_outbox_rizoma4.py` lee de RabbitMQ y persiste en SQLite vía `volcado_atomico_epistemico()`

2. **Rizoma4 → Cuenta:**
   - `rizoma4/kernel/persistencia_v2.py` escribe al outbox al crear asientos vía `volcado_atomico_epistemico()`
   - `rizoma4/scripts/worker_publicador_outbox_inverso.py` lee el outbox y publica a RabbitMQ (cola `cuenta.asientos`)
   - `scripts/consumidor_outbox_cuenta.py` lee de RabbitMQ y persiste en PostgreSQL vía API externa

### Nuevos módulos de infraestructura

| Módulo | Propósito |
|--------|-----------|
| `infra/bus_mensajes.py` | Publicar/consumir eventos RabbitMQ, configurar DLQ, trazado en cabeceras |
| `infra/schema_registry.py` | Registro, validación y migración de esquemas JSON de mensajes |
| `infra/tracing.py` | Contexto de trazado distribuido (trace_id, span_id, padre_id) |
| `infra/prometheus_metrics.py` | Contadores y servidor HTTP /metrics para Prometheus |
| `infra/tipos_evento.py` | Registro de tipos de evento sincronizables (asiento_creado, autorizacion_otorgada, reclasificacion) |

## 7. Gobernanza
matriz_competencias.md, actas en gobernanza/.

## 8. Ejecutar pruebas de integración

```bash
# Pruebas E2E outbox
CONTA_PG_HOST=localhost CONTA_PG_PORT=5432 CONTA_PG_DB=conta_rizoma4 \
CONTA_PG_USER=postgres CONTA_PG_PASSWORD=postgres \
PYTHONPATH="/home/ruben/MyProyecto/rizoma4" \
.venv/bin/python -m pytest tests/test_integracion_outbox_e2e.py -v

# Pruebas de autenticación
.venv/bin/python -m pytest tests/test_auth_servicios.py -v

# Pruebas de resiliencia y carga
.venv/bin/python -m pytest tests/test_resiliencia_carga.py -v
```

---

