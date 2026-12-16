-- Fase 9: tablas de negocio del dominio no económico Energía Renovable (subdominio R).
-- Tabla de operaciones y tabla de líneas de concepto.

-- ─── Energía Renovable ────────────────────────────────────────────────────

CREATE TABLE IF NOT EXISTS operaciones_energia_renovable (
    operacion_id           VARCHAR(50) PRIMARY KEY,
    nombre                 VARCHAR(255) NOT NULL,
    subdominio_iae_codigo  VARCHAR(5) NOT NULL DEFAULT 'R',
    tipo_operacion         VARCHAR(40) NOT NULL,
    tercero_id             VARCHAR(50),
    fecha                  DATE NOT NULL,
    importe_base_centimos  BIGINT NOT NULL DEFAULT 0,
    tipo_iva_centimos      BIGINT NOT NULL DEFAULT 0,
    estado                 VARCHAR(30) NOT NULL DEFAULT 'BORRADOR',
    observaciones          VARCHAR(500),
    arquetipo_id           VARCHAR(50),
    creado_en              TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
CREATE INDEX IF NOT EXISTS idx_op_energia_renovable_estado ON operaciones_energia_renovable(estado);
CREATE INDEX IF NOT EXISTS idx_op_energia_renovable_tipo ON operaciones_energia_renovable(tipo_operacion);

CREATE TABLE IF NOT EXISTS lineas_energia_renovable (
    linea_id          VARCHAR(50) PRIMARY KEY,
    operacion_id      VARCHAR(50) NOT NULL REFERENCES operaciones_energia_renovable(operacion_id),
    concepto          VARCHAR(255) NOT NULL,
    cantidad_centimos BIGINT NOT NULL DEFAULT 0,
    precio_unitario_centimos BIGINT NOT NULL DEFAULT 0,
    tipo_iva_centimos BIGINT NOT NULL DEFAULT 0,
    creado_en         TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
CREATE INDEX IF NOT EXISTS idx_lineas_energia_renovable_op ON lineas_energia_renovable(operacion_id);

COMMENT ON TABLE operaciones_energia_renovable IS 'Operaciones del dominio energía renovable (parques eólicos, solares, autoconsumo) con contabilidad PGC.';
COMMENT ON TABLE lineas_energia_renovable IS 'Líneas de concepto de operaciones de energía renovable.';
