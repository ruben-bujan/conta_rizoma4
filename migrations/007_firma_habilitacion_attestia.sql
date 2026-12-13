-- 007: firma de habilitacion de attestia en asientos (visado)
-- La columna firma_hex almacena la firma criptografica de attestia que
-- acredita que el asiento ha sido habilitado para ser proporcionado a
-- rizoma4 u otras aplicaciones consumidoras.
-- Corregido 03/12/2026: firma_hex pasa de VARCHAR(128) a VARCHAR(512) para
-- albergar firmas RSA-PSS 2048 bits (~512 caracteres hex).
ALTER TABLE asiento_contable
    ALTER COLUMN firma_hex TYPE VARCHAR(512);

-- Columna alerta para registrar el motivo de cuarentena (p. ej.
-- HABILITACION_ATTESTIA_REQUERIDA) cuando el rizomizador rechaza un asiento.
ALTER TABLE asiento_contable
    ADD COLUMN IF NOT EXISTS alerta VARCHAR(255);

-- Columna aprobado_por para registrar el operario que aprueba un asiento
-- visado (segregacion de funciones: creador != visador != aprobador).
ALTER TABLE asiento_contable
    ADD COLUMN IF NOT EXISTS aprobado_por VARCHAR(100);

CREATE INDEX IF NOT EXISTS idx_asiento_firma_hex
    ON asiento_contable(firma_hex)
    WHERE firma_hex IS NOT NULL;

CREATE INDEX IF NOT EXISTS idx_asiento_alerta
    ON asiento_contable(alerta)
    WHERE alerta IS NOT NULL;
