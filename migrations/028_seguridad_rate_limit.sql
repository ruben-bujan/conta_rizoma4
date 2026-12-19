-- Límite de peticiones persistido en PostgreSQL.
-- Complementa 025_seguridad_operativa.sql (eventos y bloqueo de login).
-- Permite compartir el contador entre réplicas y sobrevivir reinicios.

CREATE TABLE IF NOT EXISTS seguridad_rate_limit (
    ip             VARCHAR(45) NOT NULL,
    endpoint       VARCHAR(255) NOT NULL,
    ventana_inicio TIMESTAMPTZ NOT NULL,
    contador       INTEGER NOT NULL DEFAULT 0,
    actualizado_en TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    PRIMARY KEY (ip, endpoint, ventana_inicio)
);

CREATE INDEX IF NOT EXISTS idx_seg_rate_limit_ventana
    ON seguridad_rate_limit(ventana_inicio);

COMMENT ON TABLE seguridad_rate_limit IS
    'Contadores de rate limiting por IP, endpoint y ventana de tiempo.';
