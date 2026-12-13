-- Fase 8: tablas de negocio de dominios no económicos con contabilidad PGC.
-- Dominios: ciencia (C), clinico (L), fiabilidad (F), informatica (I), juridico (J).
-- Cada dominio dispone de tabla de operaciones y tabla de líneas de concepto.

-- ─── Ciencia ───────────────────────────────────────────────────────────────

CREATE TABLE IF NOT EXISTS operaciones_ciencia (
    operacion_id           VARCHAR(50) PRIMARY KEY,
    nombre                 VARCHAR(255) NOT NULL,
    subdominio_iae_codigo  VARCHAR(5) NOT NULL DEFAULT 'C',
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
CREATE INDEX IF NOT EXISTS idx_op_ciencia_estado ON operaciones_ciencia(estado);
CREATE INDEX IF NOT EXISTS idx_op_ciencia_tipo ON operaciones_ciencia(tipo_operacion);

CREATE TABLE IF NOT EXISTS lineas_ciencia (
    linea_id          VARCHAR(50) PRIMARY KEY,
    operacion_id      VARCHAR(50) NOT NULL REFERENCES operaciones_ciencia(operacion_id),
    concepto          VARCHAR(255) NOT NULL,
    cantidad_centimos BIGINT NOT NULL DEFAULT 0,
    precio_unitario_centimos BIGINT NOT NULL DEFAULT 0,
    tipo_iva_centimos BIGINT NOT NULL DEFAULT 0,
    creado_en         TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
CREATE INDEX IF NOT EXISTS idx_lineas_ciencia_op ON lineas_ciencia(operacion_id);

-- ─── Clínico ───────────────────────────────────────────────────────────────

CREATE TABLE IF NOT EXISTS operaciones_clinico (
    operacion_id           VARCHAR(50) PRIMARY KEY,
    nombre                 VARCHAR(255) NOT NULL,
    subdominio_iae_codigo  VARCHAR(5) NOT NULL DEFAULT 'L',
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
CREATE INDEX IF NOT EXISTS idx_op_clinico_estado ON operaciones_clinico(estado);
CREATE INDEX IF NOT EXISTS idx_op_clinico_tipo ON operaciones_clinico(tipo_operacion);

CREATE TABLE IF NOT EXISTS lineas_clinico (
    linea_id          VARCHAR(50) PRIMARY KEY,
    operacion_id      VARCHAR(50) NOT NULL REFERENCES operaciones_clinico(operacion_id),
    concepto          VARCHAR(255) NOT NULL,
    cantidad_centimos BIGINT NOT NULL DEFAULT 0,
    precio_unitario_centimos BIGINT NOT NULL DEFAULT 0,
    tipo_iva_centimos BIGINT NOT NULL DEFAULT 0,
    creado_en         TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
CREATE INDEX IF NOT EXISTS idx_lineas_clinico_op ON lineas_clinico(operacion_id);

-- ─── Fiabilidad ────────────────────────────────────────────────────────────

CREATE TABLE IF NOT EXISTS operaciones_fiabilidad (
    operacion_id           VARCHAR(50) PRIMARY KEY,
    nombre                 VARCHAR(255) NOT NULL,
    subdominio_iae_codigo  VARCHAR(5) NOT NULL DEFAULT 'F',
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
CREATE INDEX IF NOT EXISTS idx_op_fiabilidad_estado ON operaciones_fiabilidad(estado);
CREATE INDEX IF NOT EXISTS idx_op_fiabilidad_tipo ON operaciones_fiabilidad(tipo_operacion);

CREATE TABLE IF NOT EXISTS lineas_fiabilidad (
    linea_id          VARCHAR(50) PRIMARY KEY,
    operacion_id      VARCHAR(50) NOT NULL REFERENCES operaciones_fiabilidad(operacion_id),
    concepto          VARCHAR(255) NOT NULL,
    cantidad_centimos BIGINT NOT NULL DEFAULT 0,
    precio_unitario_centimos BIGINT NOT NULL DEFAULT 0,
    tipo_iva_centimos BIGINT NOT NULL DEFAULT 0,
    creado_en         TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
CREATE INDEX IF NOT EXISTS idx_lineas_fiabilidad_op ON lineas_fiabilidad(operacion_id);

-- ─── Informática ───────────────────────────────────────────────────────────

CREATE TABLE IF NOT EXISTS operaciones_informatica (
    operacion_id           VARCHAR(50) PRIMARY KEY,
    nombre                 VARCHAR(255) NOT NULL,
    subdominio_iae_codigo  VARCHAR(5) NOT NULL DEFAULT 'I',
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
CREATE INDEX IF NOT EXISTS idx_op_informatica_estado ON operaciones_informatica(estado);
CREATE INDEX IF NOT EXISTS idx_op_informatica_tipo ON operaciones_informatica(tipo_operacion);

CREATE TABLE IF NOT EXISTS lineas_informatica (
    linea_id          VARCHAR(50) PRIMARY KEY,
    operacion_id      VARCHAR(50) NOT NULL REFERENCES operaciones_informatica(operacion_id),
    concepto          VARCHAR(255) NOT NULL,
    cantidad_centimos BIGINT NOT NULL DEFAULT 0,
    precio_unitario_centimos BIGINT NOT NULL DEFAULT 0,
    tipo_iva_centimos BIGINT NOT NULL DEFAULT 0,
    creado_en         TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
CREATE INDEX IF NOT EXISTS idx_lineas_informatica_op ON lineas_informatica(operacion_id);

-- ─── Jurídico ──────────────────────────────────────────────────────────────

CREATE TABLE IF NOT EXISTS operaciones_juridico (
    operacion_id           VARCHAR(50) PRIMARY KEY,
    nombre                 VARCHAR(255) NOT NULL,
    subdominio_iae_codigo  VARCHAR(5) NOT NULL DEFAULT 'J',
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
CREATE INDEX IF NOT EXISTS idx_op_juridico_estado ON operaciones_juridico(estado);
CREATE INDEX IF NOT EXISTS idx_op_juridico_tipo ON operaciones_juridico(tipo_operacion);

CREATE TABLE IF NOT EXISTS lineas_juridico (
    linea_id          VARCHAR(50) PRIMARY KEY,
    operacion_id      VARCHAR(50) NOT NULL REFERENCES operaciones_juridico(operacion_id),
    concepto          VARCHAR(255) NOT NULL,
    cantidad_centimos BIGINT NOT NULL DEFAULT 0,
    precio_unitario_centimos BIGINT NOT NULL DEFAULT 0,
    tipo_iva_centimos BIGINT NOT NULL DEFAULT 0,
    creado_en         TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
CREATE INDEX IF NOT EXISTS idx_lineas_juridico_op ON lineas_juridico(operacion_id);

COMMENT ON TABLE operaciones_ciencia IS 'Operaciones del dominio ciencia (metaciencia/replicación) con contabilidad PGC.';
COMMENT ON TABLE operaciones_clinico IS 'Operaciones del dominio clínico (seguridad del paciente) con contabilidad PGC.';
COMMENT ON TABLE operaciones_fiabilidad IS 'Operaciones del dominio fiabilidad (postmortem/SRE) con contabilidad PGC.';
COMMENT ON TABLE operaciones_informatica IS 'Operaciones del dominio informática (servicios TI) con contabilidad PGC.';
COMMENT ON TABLE operaciones_juridico IS 'Operaciones del dominio jurídico (servicios legales) con contabilidad PGC.';
