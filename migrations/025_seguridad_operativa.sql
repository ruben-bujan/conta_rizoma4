-- Fase 11: persistencia de seguridad operativa (ítem 5 carencia D).
-- Tabla de eventos de seguridad inmutable para auditoría jurídica.
-- Sobrevive reinicios del servicio; fuente de verdad para rate limiting
-- y bloqueo de login.

CREATE TABLE IF NOT EXISTS seguridad_eventos (
    evento_id    VARCHAR(20) PRIMARY KEY,
    timestamp    TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    tipo         VARCHAR(40) NOT NULL,
    actor_id     VARCHAR(100),
    ip           VARCHAR(45) NOT NULL,
    endpoint     VARCHAR(255) NOT NULL,
    detalle      TEXT NOT NULL,
    creado_en    TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_seg_eventos_tipo ON seguridad_eventos(tipo);
CREATE INDEX IF NOT EXISTS idx_seg_eventos_actor ON seguridad_eventos(actor_id);
CREATE INDEX IF NOT EXISTS idx_seg_eventos_timestamp ON seguridad_eventos(timestamp);
CREATE INDEX IF NOT EXISTS idx_seg_eventos_ip ON seguridad_eventos(ip);

COMMENT ON TABLE seguridad_eventos IS 'Ledger inmutable de eventos de seguridad operativa (login, rate limit, denegaciones).';
COMMENT ON COLUMN seguridad_eventos.tipo IS 'LOGIN_EXITOSO, LOGIN_FALLIDO, BLOQUEO_LOGIN, DENEGACION_ACCESO, RATE_LIMIT';
COMMENT ON COLUMN seguridad_eventos.evento_id IS 'Identificador único del evento de seguridad (SEG-NNNNNN).';

-- ─── Persistencia de intentos de login (bloqueo que sobrevive reinicios) ───

CREATE TABLE IF NOT EXISTS seguridad_login_estado (
    identificador     VARCHAR(100) PRIMARY KEY,
    intentos_fallidos INTEGER NOT NULL DEFAULT 0,
    bloqueado_hasta   TIMESTAMPTZ,
    ultimo_intento    TIMESTAMPTZ,
    actualizado_en    TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_seg_login_bloqueado ON seguridad_login_estado(bloqueado_hasta);

COMMENT ON TABLE seguridad_login_estado IS 'Estado de intentos de login por identificador, persistido para sobrevivir reinicios.';
