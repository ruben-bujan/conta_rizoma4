#!/bin/bash
export CONTA_PG_HOST=/run/postgresql
export CONTA_PG_PORT=5432
export CONTA_PG_DB=conta_rizoma4
export CONTA_PG_USER=ruben
export CONTA_PG_PASSWORD=x
exec /home/ruben/MyProyecto/venv/bin/uvicorn conta_rizoma4.api.main:app --host 0.0.0.0 --port 8000
