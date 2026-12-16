-- Fase 9: tablas de negocio del dominio no económico Consultoría (subdominio V).
-- Tabla de operaciones y tabla de líneas de concepto.

-- ─── Consultoría ──────────────────────────────────────────────────────────

CREATE TABLE IF NOT EXISTS operaciones_consultoria (
    operacion_id           VARCHAR(50) PRIMARY KEY,
    nombre                 VARCHAR(255) NOT NULL,
    subdominio_iae_codigo  VARCHAR(5) NOT NULL DEFAULT 'V',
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
CREATE INDEX IF NOT EXISTS idx_op_consultoria_estado ON operaciones_consultoria(estado);
CREATE INDEX IF NOT EXISTS idx_op_consultoria_tipo ON operaciones_consultoria(tipo_operacion);

CREATE TABLE IF NOT EXISTS lineas_consultoria (
    linea_id          VARCHAR(50) PRIMARY KEY,
    operacion_id      VARCHAR(50) NOT NULL REFERENCES operaciones_consultoria(operacion_id),
    concepto          VARCHAR(255) NOT NULL,
    cantidad_centimos BIGINT NOT NULL DEFAULT 0,
    precio_unitario_centimos BIGINT NOT NULL DEFAULT 0,
    tipo_iva_centimos BIGINT NOT NULL DEFAULT 0,
    creado_en         TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
CREATE INDEX IF NOT EXISTS idx_lineas_consultoria_op ON lineas_consultoria(operacion_id);

COMMENT ON TABLE operaciones_consultoria IS 'Operaciones del dominio consultoría (servicios empresariales, auditoría, asesoría) con contabilidad PGC.';
COMMENT ON TABLE lineas_consultoria IS 'Líneas de concepto de operaciones de consultoría.';
