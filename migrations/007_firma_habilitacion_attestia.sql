-- 007: firma de habilitacion de attestia en asientos (visado)
-- La columna firma_hex almacena la firma criptografica de attestia que
-- acredita que el asiento ha sido habilitado para ser proporcionado a
-- rizoma4 u otras aplicaciones consumidoras.
ALTER TABLE asiento_contable
    ADD COLUMN IF NOT EXISTS firma_hex VARCHAR(128);

CREATE INDEX IF NOT EXISTS idx_asiento_firma_hex
    ON asiento_contable(firma_hex)
    WHERE firma_hex IS NOT NULL;
