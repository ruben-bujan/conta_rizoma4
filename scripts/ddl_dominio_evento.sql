CREATE TABLE IF NOT EXISTS dominio_evento (
    entidad_id VARCHAR(100) NOT NULL,
    evento_id VARCHAR(100) NOT NULL,
    indice BIGINT NOT NULL,
    tipo VARCHAR(100) NOT NULL,
    objeto_tipo VARCHAR(50) NOT NULL,
    objeto_id VARCHAR(100) NOT NULL,
    actor_id VARCHAR(100) NOT NULL,
    timestamp TIMESTAMPTZ NOT NULL,
    estado_anterior JSONB,
    estado_posterior JSONB,
    motivo TEXT,
    referencias JSONB NOT NULL DEFAULT '[]'::jsonb,
    payload JSONB NOT NULL DEFAULT '{}'::jsonb,
    huella VARCHAR(64) NOT NULL,
    hash_previo VARCHAR(64) NOT NULL,
    hash VARCHAR(64) NOT NULL,
    PRIMARY KEY (entidad_id, evento_id),
    UNIQUE (entidad_id, indice)
);

CREATE INDEX IF NOT EXISTS idx_dominio_evento_timestamp
    ON dominio_evento(entidad_id, timestamp, indice);
