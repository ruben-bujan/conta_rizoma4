-- Fase 9: tablas de negocio del dominio no económico Educación (subdominio E).
-- Tabla de operaciones y tabla de líneas de concepto.

-- ─── Educación ───────────────────────────────────────────────────────────

CREATE TABLE IF NOT EXISTS operaciones_educacion (
    operacion_id           VARCHAR(50) PRIMARY KEY,
    nombre                 VARCHAR(255) NOT NULL,
    subdominio_iae_codigo  VARCHAR(5) NOT NULL DEFAULT 'E',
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
CREATE INDEX IF NOT EXISTS idx_op_educacion_estado ON operaciones_educacion(estado);
CREATE INDEX IF NOT EXISTS idx_op_educacion_tipo ON operaciones_educacion(tipo_operacion);

CREATE TABLE IF NOT EXISTS lineas_educacion (
    linea_id          VARCHAR(50) PRIMARY KEY,
    operacion_id      VARCHAR(50) NOT NULL REFERENCES operaciones_educacion(operacion_id),
    concepto          VARCHAR(255) NOT NULL,
    cantidad_centimos BIGINT NOT NULL DEFAULT 0,
    precio_unitario_centimos BIGINT NOT NULL DEFAULT 0,
    tipo_iva_centimos BIGINT NOT NULL DEFAULT 0,
    creado_en         TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
CREATE INDEX IF NOT EXISTS idx_lineas_educacion_op ON lineas_educacion(operacion_id);

COMMENT ON TABLE operaciones_educacion IS 'Operaciones del dominio educación (servicios docentes) con contabilidad PGC.';
COMMENT ON TABLE lineas_educacion IS 'Líneas de concepto de operaciones de educación.';
