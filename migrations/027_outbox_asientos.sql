-- Fase 13: Outbox de sincronización conta-rizoma4 -> rizoma4.
-- Tabla de eventos de salida para coordinación bidireccional con el
-- núcleo epistémico de rizoma4 (contabilidad multidimensional).
--
-- Patrón Outbox: cada asiento creado en cuenta se escribe en esta tabla
-- dentro de la MISMA transacción que el asiento contable. Un worker
-- publicador lee las filas no procesadas y las envía al bus de mensajes
-- (RabbitMQ/Kafka) o directamente a rizoma4 vía HTTP.
--
-- Cuando el bus de mensajes esté disponible, este esquema se mantiene
-- igual: el publicador lee de aquí y publica al bus; el consumidor de
-- rizoma4 lee del bus y confirma el procesamiento.

CREATE TABLE IF NOT EXISTS outbox_asientos (
    id SERIAL PRIMARY KEY,
    agregado_tipo VARCHAR(50) NOT NULL,
    agregado_id VARCHAR(100) NOT NULL,
    evento_tipo VARCHAR(50) NOT NULL,
    payload JSONB NOT NULL,
    idempotency_key VARCHAR(100) NOT NULL UNIQUE,
    creado_en TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    procesado BOOLEAN NOT NULL DEFAULT FALSE,
    procesado_en TIMESTAMPTZ,
    intentos INTEGER NOT NULL DEFAULT 0,
    ultimo_error TEXT,
    publicado_en_bus BOOLEAN NOT NULL DEFAULT FALSE,
    publicado_en TIMESTAMPTZ
);

CREATE INDEX IF NOT EXISTS idx_outbox_no_procesado
    ON outbox_asientos(procesado, creado_en);
CREATE INDEX IF NOT EXISTS idx_outbox_idempotency
    ON outbox_asientos(idempotency_key);
CREATE INDEX IF NOT EXISTS idx_outbox_no_publicado
    ON outbox_asientos(publicado_en_bus, creado_en);

COMMENT ON TABLE outbox_asientos IS 'Ledger de eventos de salida para sincronizar asientos de cuenta con rizoma4 (patrón Outbox).';
COMMENT ON COLUMN outbox_asientos.idempotency_key IS 'Clave única para evitar duplicados al reenviar el mismo evento.';
COMMENT ON COLUMN outbox_asientos.publicado_en_bus IS 'Indica si el evento ya fue publicado al bus de mensajes (RabbitMQ/Kafka).';

-- ─── Tabla de confirmación de procesamiento (ack) ───
-- Cuando rizoma4 procesa correctamente un evento, escribe aquí para
-- evitar reprocesarlo si el mensaje se entrega dos veces (at-least-once).

CREATE TABLE IF NOT EXISTS outbox_asientos_ack (
    idempotency_key VARCHAR(100) PRIMARY KEY,
    agregado_tipo VARCHAR(50) NOT NULL,
    agregado_id VARCHAR(100) NOT NULL,
    procesado_en TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    estado VARCHAR(50) NOT NULL DEFAULT 'procesado'
);

CREATE INDEX IF NOT EXISTS idx_outbox_ack_agregado
    ON outbox_asientos_ack(agregado_tipo, agregado_id);

COMMENT ON TABLE outbox_asientos_ack IS 'Confirmaciones de procesamiento de eventos de salida (idempotencia del consumidor).';
