# Manual de instalación — conta-rizoma4

1. Instalar rizoma4: `cd ~/MyProyecto/rizoma4 && pip install -e .`
2. Instalar conta-rizoma4: `pip install conta_rizoma4-0.1.0-py3-none-any.whl` o `pip install -e '.[test]'`
3. Copiar `config/conta_config.json.example` → `config/conta_config.json` y ajustar.
4. Seed PGC: `python scripts/seed_pgc.py` (requiere MARIADB_PASSWORD)
5. DDL: aplicar scripts/ddl_*.sql en PostgreSQL (incluye scripts/ddl_dominio_evento.sql, scripts/ddl_numeracion.sql)
6. Arrancar: `uvicorn conta_rizoma4.api.main:app --port 8004` (puerto 8004; reasignado desde 8001 para evitar conflicto con rizoma4 8001, attestia 8002, JV-VECTOR 8003).
7. Autenticación: configurar `CONTA_JWT_SECRET`; obtener token con `POST /auth/login` (email/password).

## Despliegue con Docker

El proyecto incluye `Dockerfile` y se integra en el `docker-compose.yml` de la suite (raíz de `~/MyProyecto`):

```bash
cd ~/MyProyecto
docker compose up -d
```

conta-rizoma4 queda accesible en el puerto 8004 (detrás de nginx TLS en 443).
