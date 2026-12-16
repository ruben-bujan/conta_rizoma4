-- Fase 9: tablas de negocio del dominio no económico Turismo (subdominio W).
-- Tabla de operaciones y tabla de líneas de concepto.

-- ─── Turismo ──────────────────────────────────────────────────────────────

CREATE TABLE IF NOT EXISTS operaciones_turismo (
    operacion_id           VARCHAR(50) PRIMARY KEY,
    nombre                 VARCHAR(255) NOT NULL,
    subdominio_iae_codigo  VARCHAR(5) NOT NULL DEFAULT 'W',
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
CREATE INDEX IF NOT EXISTS idx_op_turismo_estado ON operaciones_turismo(estado);
CREATE INDEX IF NOT EXISTS idx_op_turismo_tipo ON operaciones_turismo(tipo_operacion);

CREATE TABLE IF NOT EXISTS lineas_turismo (
    linea_id          VARCHAR(50) PRIMARY KEY,
    operacion_id      VARCHAR(50) NOT NULL REFERENCES operaciones_turismo(operacion_id),
    concepto          VARCHAR(255) NOT NULL,
    cantidad_centimos BIGINT NOT NULL DEFAULT 0,
    precio_unitario_centimos BIGINT NOT NULL DEFAULT 0,
    tipo_iva_centimos BIGINT NOT NULL DEFAULT 0,
    creado_en         TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
CREATE INDEX IF NOT EXISTS idx_lineas_turismo_op ON lineas_turismo(operacion_id);

COMMENT ON TABLE operaciones_turismo IS 'Operaciones del dominio turismo (agencias y operadores turísticos) con contabilidad PGC.';
COMMENT ON TABLE lineas_turismo IS 'Líneas de concepto de operaciones de turismo.';
