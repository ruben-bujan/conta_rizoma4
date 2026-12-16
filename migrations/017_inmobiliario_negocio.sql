-- Fase 9: tablas de negocio del dominio no económico Inmobiliario (subdominio M).
-- Tabla de operaciones y tabla de líneas de concepto.

-- ─── Inmobiliario ─────────────────────────────────────────────────────────

CREATE TABLE IF NOT EXISTS operaciones_inmobiliario (
    operacion_id           VARCHAR(50) PRIMARY KEY,
    nombre                 VARCHAR(255) NOT NULL,
    subdominio_iae_codigo  VARCHAR(5) NOT NULL DEFAULT 'M',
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
CREATE INDEX IF NOT EXISTS idx_op_inmobiliario_estado ON operaciones_inmobiliario(estado);
CREATE INDEX IF NOT EXISTS idx_op_inmobiliario_tipo ON operaciones_inmobiliario(tipo_operacion);

CREATE TABLE IF NOT EXISTS lineas_inmobiliario (
    linea_id          VARCHAR(50) PRIMARY KEY,
    operacion_id      VARCHAR(50) NOT NULL REFERENCES operaciones_inmobiliario(operacion_id),
    concepto          VARCHAR(255) NOT NULL,
    cantidad_centimos BIGINT NOT NULL DEFAULT 0,
    precio_unitario_centimos BIGINT NOT NULL DEFAULT 0,
    tipo_iva_centimos BIGINT NOT NULL DEFAULT 0,
    creado_en         TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
CREATE INDEX IF NOT EXISTS idx_lineas_inmobiliario_op ON lineas_inmobiliario(operacion_id);

COMMENT ON TABLE operaciones_inmobiliario IS 'Operaciones del dominio inmobiliario (compraventa y alquiler) con contabilidad PGC.';
COMMENT ON TABLE lineas_inmobiliario IS 'Líneas de concepto de operaciones inmobiliarias.';
