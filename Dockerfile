# syntax=docker/dockerfile:1.7
FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PYTHONPATH=/app/rizoma4:/app \
    CONTA_PG_HOST=db \
    CONTA_PG_PORT=5432

RUN apt-get update \
    && apt-get install -y --no-install-recommends ca-certificates gnupg postgresql-client \
    && rm -rf /var/lib/apt/lists/*

RUN useradd --create-home --uid 10001 conta

WORKDIR /app

COPY pyproject.toml README.md /app/
COPY rizoma4 /app/rizoma4
COPY conta_rizoma4 /app/conta_rizoma4
COPY gobernanza /app/gobernanza
COPY scripts /app/scripts
COPY migrations /app/migrations
COPY tests/testdata /app/tests/testdata
COPY config/empresas.yaml.example /app/config/empresas.yaml
COPY config/empresas.yaml.example /app/config/empresas.yaml.example

RUN python -c 'import subprocess, sys, tomllib; datos=tomllib.load(open("/app/pyproject.toml", "rb")); reqs=[r for r in datos["project"]["dependencies"] if not r.startswith("rizoma4")]; subprocess.check_call([sys.executable, "-m", "pip", "install", "--no-cache-dir", "--upgrade", "pip"]); subprocess.check_call([sys.executable, "-m", "pip", "install", "--no-cache-dir", *reqs, "pytest>=9.0"])' \
    && python -m pip install --no-cache-dir psycopg2-binary \
    && python -m pip install --no-cache-dir --no-deps /app \
    && chown -R conta:conta /app

USER conta

EXPOSE 8004

HEALTHCHECK --interval=10s --timeout=5s --start-period=20s --retries=6 CMD python -c 'import urllib.request; urllib.request.urlopen("http://127.0.0.1:8004/health", timeout=5).read()'

CMD ["uvicorn", "conta_rizoma4.api.main:app", "--host", "0.0.0.0", "--port", "8004"]
