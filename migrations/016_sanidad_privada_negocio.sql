-- Fase 9: tablas de negocio del dominio no económico Sanidad Privada (subdominio S).
-- Tabla de operaciones y tabla de líneas de concepto.

-- ─── Sanidad Privada ──────────────────────────────────────────────────────

CREATE TABLE IF NOT EXISTS operaciones_sanidad_privada (
    operacion_id           VARCHAR(50) PRIMARY KEY,
    nombre                 VARCHAR(255) NOT NULL,
    subdominio_iae_codigo  VARCHAR(5) NOT NULL DEFAULT 'S',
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
CREATE INDEX IF NOT EXISTS idx_op_sanidad_privada_estado ON operaciones_sanidad_privada(estado);
CREATE INDEX IF NOT EXISTS idx_op_sanidad_privada_tipo ON operaciones_sanidad_privada(tipo_operacion);

CREATE TABLE IF NOT EXISTS lineas_sanidad_privada (
    linea_id          VARCHAR(50) PRIMARY KEY,
    operacion_id      VARCHAR(50) NOT NULL REFERENCES operaciones_sanidad_privada(operacion_id),
    concepto          VARCHAR(255) NOT NULL,
    cantidad_centimos BIGINT NOT NULL DEFAULT 0,
    precio_unitario_centimos BIGINT NOT NULL DEFAULT 0,
    tipo_iva_centimos BIGINT NOT NULL DEFAULT 0,
    creado_en         TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
CREATE INDEX IF NOT EXISTS idx_lineas_sanidad_privada_op ON lineas_sanidad_privada(operacion_id);

COMMENT ON TABLE operaciones_sanidad_privada IS 'Operaciones del dominio sanidad privada (servicios sanitarios) con contabilidad PGC.';
COMMENT ON TABLE lineas_sanidad_privada IS 'Líneas de concepto de operaciones de sanidad privada.';
