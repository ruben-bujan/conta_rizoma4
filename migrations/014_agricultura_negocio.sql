-- Fase 9: tablas de negocio del dominio no económico Agricultura (subdominio A).
-- Tabla de operaciones y tabla de líneas de concepto.

-- ─── Agricultura ───────────────────────────────────────────────────────────

CREATE TABLE IF NOT EXISTS operaciones_agricultura (
    operacion_id           VARCHAR(50) PRIMARY KEY,
    nombre                 VARCHAR(255) NOT NULL,
    subdominio_iae_codigo  VARCHAR(5) NOT NULL DEFAULT 'A',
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
CREATE INDEX IF NOT EXISTS idx_op_agricultura_estado ON operaciones_agricultura(estado);
CREATE INDEX IF NOT EXISTS idx_op_agricultura_tipo ON operaciones_agricultura(tipo_operacion);

CREATE TABLE IF NOT EXISTS lineas_agricultura (
    linea_id          VARCHAR(50) PRIMARY KEY,
    operacion_id      VARCHAR(50) NOT NULL REFERENCES operaciones_agricultura(operacion_id),
    concepto          VARCHAR(255) NOT NULL,
    cantidad_centimos BIGINT NOT NULL DEFAULT 0,
    precio_unitario_centimos BIGINT NOT NULL DEFAULT 0,
    tipo_iva_centimos BIGINT NOT NULL DEFAULT 0,
    creado_en         TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
CREATE INDEX IF NOT EXISTS idx_lineas_agricultura_op ON lineas_agricultura(operacion_id);

COMMENT ON TABLE operaciones_agricultura IS 'Operaciones del dominio agricultura (sector primario) con contabilidad PGC.';
COMMENT ON TABLE lineas_agricultura IS 'Líneas de concepto de operaciones de agricultura.';
