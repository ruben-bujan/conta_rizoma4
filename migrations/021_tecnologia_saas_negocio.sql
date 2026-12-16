-- Fase 9: tablas de negocio del dominio no económico Tecnología SaaS (subdominio T).
-- Tabla de operaciones y tabla de líneas de concepto.

-- ─── Tecnología SaaS ──────────────────────────────────────────────────────

CREATE TABLE IF NOT EXISTS operaciones_tecnologia_saas (
    operacion_id           VARCHAR(50) PRIMARY KEY,
    nombre                 VARCHAR(255) NOT NULL,
    subdominio_iae_codigo  VARCHAR(5) NOT NULL DEFAULT 'T',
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
CREATE INDEX IF NOT EXISTS idx_op_tecnologia_saas_estado ON operaciones_tecnologia_saas(estado);
CREATE INDEX IF NOT EXISTS idx_op_tecnologia_saas_tipo ON operaciones_tecnologia_saas(tipo_operacion);

CREATE TABLE IF NOT EXISTS lineas_tecnologia_saas (
    linea_id          VARCHAR(50) PRIMARY KEY,
    operacion_id      VARCHAR(50) NOT NULL REFERENCES operaciones_tecnologia_saas(operacion_id),
    concepto          VARCHAR(255) NOT NULL,
    cantidad_centimos BIGINT NOT NULL DEFAULT 0,
    precio_unitario_centimos BIGINT NOT NULL DEFAULT 0,
    tipo_iva_centimos BIGINT NOT NULL DEFAULT 0,
    creado_en         TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
CREATE INDEX IF NOT EXISTS idx_lineas_tecnologia_saas_op ON lineas_tecnologia_saas(operacion_id);

COMMENT ON TABLE operaciones_tecnologia_saas IS 'Operaciones del dominio tecnología SaaS (software como servicio) con contabilidad PGC.';
COMMENT ON TABLE lineas_tecnologia_saas IS 'Líneas de concepto de operaciones de tecnología SaaS.';
