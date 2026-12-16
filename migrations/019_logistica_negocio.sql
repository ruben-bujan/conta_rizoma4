-- Fase 9: tablas de negocio del dominio no económico Logística (subdominio G).
-- Tabla de operaciones y tabla de líneas de concepto.

-- ─── Logística ────────────────────────────────────────────────────────────

CREATE TABLE IF NOT EXISTS operaciones_logistica (
    operacion_id           VARCHAR(50) PRIMARY KEY,
    nombre                 VARCHAR(255) NOT NULL,
    subdominio_iae_codigo  VARCHAR(5) NOT NULL DEFAULT 'G',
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
CREATE INDEX IF NOT EXISTS idx_op_logistica_estado ON operaciones_logistica(estado);
CREATE INDEX IF NOT EXISTS idx_op_logistica_tipo ON operaciones_logistica(tipo_operacion);

CREATE TABLE IF NOT EXISTS lineas_logistica (
    linea_id          VARCHAR(50) PRIMARY KEY,
    operacion_id      VARCHAR(50) NOT NULL REFERENCES operaciones_logistica(operacion_id),
    concepto          VARCHAR(255) NOT NULL,
    cantidad_centimos BIGINT NOT NULL DEFAULT 0,
    precio_unitario_centimos BIGINT NOT NULL DEFAULT 0,
    tipo_iva_centimos BIGINT NOT NULL DEFAULT 0,
    creado_en         TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
CREATE INDEX IF NOT EXISTS idx_lineas_logistica_op ON lineas_logistica(operacion_id);

COMMENT ON TABLE operaciones_logistica IS 'Operaciones del dominio logística (almacenamiento, distribución) con contabilidad PGC.';
COMMENT ON TABLE lineas_logistica IS 'Líneas de concepto de operaciones de logística.';
