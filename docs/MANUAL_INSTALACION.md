# Manual de instalación — conta-rizoma4

1. Instalar rizoma4: `cd ~/MyProyecto/rizoma4 && pip install -e .`
2. Instalar conta-rizoma4: `pip install conta_rizoma4-0.1.0-py3-none-any.whl` o `pip install -e '.[test]'`
3. Copiar `config/conta_config.json.example` → `config/conta_config.json` y ajustar.
4. Seed PGC: `python scripts/seed_pgc.py` (requiere MARIADB_PASSWORD)
5. DDL: aplicar scripts/ddl_*.sql en PostgreSQL (incluye scripts/ddl_dominio_evento.sql, scripts/ddl_numeracion.sql)
6. Arrancar: `uvicorn conta_rizoma4.api.main:app --port 8004` (puerto 8004; reasignado desde 8001 para evitar conflicto con rizoma4 8001, attestia 8002, JV-VECTOR 8003).
7. Autenticación: configurar `CONTA_JWT_SECRET`; obtener token con `POST /auth/login` (email/password).
8. **Sincronización con rizoma4:** levantar RabbitMQ y los workers de outbox (ver sección Despliegue con Docker).

## Despliegue con Docker

El proyecto incluye `Dockerfile` y se integra en el `docker-compose.yml` de la suite (raíz de `~/MyProyecto`):

```bash
cd ~/MyProyecto
docker compose up -d
```

conta-rizoma4 queda accesible en el puerto 8004 (detrás de nginx TLS en 443).

### Servicios incluidos en docker-compose

| Servicio | Puerto | Descripción |
|----------|--------|-------------|
| db | 5432 | PostgreSQL para conta-rizoma4 |
| rabbitmq | 5672 | Bus de mensajes para sincronización bidireccional |
| rabbitmq management | 15672 | Interfaz web de administración RabbitMQ |
| api | 8004 | API de conta-rizoma4 |
| worker-outbox-cuenta | - | Publica asientos de cuenta a rizoma4 |
| worker | - | Procesamiento de leases de cuenta |
| consumidor-outbox-cuenta | - | Consume asientos de rizoma4 a cuenta |

### Variables de entorno requeridas (.env)

```bash
# PostgreSQL
CONTA_PG_HOST=db
CONTA_PG_PORT=5432
CONTA_PG_DB=conta_rizoma4
CONTA_PG_USER=conta_app
CONTA_PG_PASSWORD=tu_contraseña_segura
CONTA_PG_URL=postgresql://conta_app:tu_contraseña@db:5432/conta_rizoma4

# JWT
CONTA_JWT_SECRET=tu_secreto_jwt_seguro_mínimo_32_caracteres

# RabbitMQ
RABBITMQ_HOST=rabbitmq
RABBITMQ_PORT=5672
RABBITMQ_USER=guest
RABBITMQ_PASS=guest

# Servicios internos
CONTA_RIZOMA4_URL=http://api:8004
RIZOMA4_URL=http://rizoma4:8001

# Tokens entre servicios (opcional)
CONTA_JWT_TOKEN=
RIZOMA4_TOKEN=

# Workers
USAR_DLQ=1
USE_DIRECT_KERNEL=0
```

### Verificar instalación

```bash
# Verificar que la API responde
curl -s http://localhost:8004/health

# Verificar RabbitMQ Management
curl -s -u guest:guest http://localhost:15672/api/overview

# Verificar colas creadas
curl -s -u guest:guest http://localhost:15672/api/queues

# Verificar sincronización bidireccional
curl -s http://localhost:8004/api-externo/docs-sincronizacion | python -m json.tool | head -30
```

