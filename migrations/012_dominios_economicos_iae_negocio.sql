-- Fase 9: tablas de negocio de dominios económicos IAE (0, 1, 2, 3, 4, 8, 9)
-- con contabilidad PGC. Cada dominio dispone de tabla de operaciones y tabla
-- de líneas de concepto.

-- ─── Ganadería independiente (IAE División 0) ─────────────────────────────

CREATE TABLE IF NOT EXISTS operaciones_ganaderia (
    operacion_id           VARCHAR(50) PRIMARY KEY,
    nombre                 VARCHAR(255) NOT NULL,
    subdominio_iae_codigo  VARCHAR(5) NOT NULL DEFAULT '0',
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
CREATE INDEX IF NOT EXISTS idx_op_ganaderia_estado ON operaciones_ganaderia(estado);
CREATE INDEX IF NOT EXISTS idx_op_ganaderia_tipo ON operaciones_ganaderia(tipo_operacion);

CREATE TABLE IF NOT EXISTS lineas_ganaderia (
    linea_id          VARCHAR(50) PRIMARY KEY,
    operacion_id      VARCHAR(50) NOT NULL REFERENCES operaciones_ganaderia(operacion_id),
    concepto          VARCHAR(255) NOT NULL,
    cantidad_centimos BIGINT NOT NULL DEFAULT 0,
    precio_unitario_centimos BIGINT NOT NULL DEFAULT 0,
    tipo_iva_centimos BIGINT NOT NULL DEFAULT 0,
    creado_en         TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
CREATE INDEX IF NOT EXISTS idx_lineas_ganaderia_op ON lineas_ganaderia(operacion_id);

-- ─── Energía y agua (IAE División 1) ──────────────────────────────────────

CREATE TABLE IF NOT EXISTS operaciones_energia (
    operacion_id           VARCHAR(50) PRIMARY KEY,
    nombre                 VARCHAR(255) NOT NULL,
    subdominio_iae_codigo  VARCHAR(5) NOT NULL DEFAULT '1',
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
CREATE INDEX IF NOT EXISTS idx_op_energia_estado ON operaciones_energia(estado);
CREATE INDEX IF NOT EXISTS idx_op_energia_tipo ON operaciones_energia(tipo_operacion);

CREATE TABLE IF NOT EXISTS lineas_energia (
    linea_id          VARCHAR(50) PRIMARY KEY,
    operacion_id      VARCHAR(50) NOT NULL REFERENCES operaciones_energia(operacion_id),
    concepto          VARCHAR(255) NOT NULL,
    cantidad_centimos BIGINT NOT NULL DEFAULT 0,
    precio_unitario_centimos BIGINT NOT NULL DEFAULT 0,
    tipo_iva_centimos BIGINT NOT NULL DEFAULT 0,
    creado_en         TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
CREATE INDEX IF NOT EXISTS idx_lineas_energia_op ON lineas_energia(operacion_id);

-- ─── Industria química y minerales no energéticos (IAE División 2) ────────

CREATE TABLE IF NOT EXISTS operaciones_industria_quimica (
    operacion_id           VARCHAR(50) PRIMARY KEY,
    nombre                 VARCHAR(255) NOT NULL,
    subdominio_iae_codigo  VARCHAR(5) NOT NULL DEFAULT '2',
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
CREATE INDEX IF NOT EXISTS idx_op_industria_quimica_estado ON operaciones_industria_quimica(estado);
CREATE INDEX IF NOT EXISTS idx_op_industria_quimica_tipo ON operaciones_industria_quimica(tipo_operacion);

CREATE TABLE IF NOT EXISTS lineas_industria_quimica (
    linea_id          VARCHAR(50) PRIMARY KEY,
    operacion_id      VARCHAR(50) NOT NULL REFERENCES operaciones_industria_quimica(operacion_id),
    concepto          VARCHAR(255) NOT NULL,
    cantidad_centimos BIGINT NOT NULL DEFAULT 0,
    precio_unitario_centimos BIGINT NOT NULL DEFAULT 0,
    tipo_iva_centimos BIGINT NOT NULL DEFAULT 0,
    creado_en         TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
CREATE INDEX IF NOT EXISTS idx_lineas_industria_quimica_op ON lineas_industria_quimica(operacion_id);

-- ─── Industrias transformadoras de metales / mecánica de precisión (IAE Div 3)

CREATE TABLE IF NOT EXISTS operaciones_industria_metales (
    operacion_id           VARCHAR(50) PRIMARY KEY,
    nombre                 VARCHAR(255) NOT NULL,
    subdominio_iae_codigo  VARCHAR(5) NOT NULL DEFAULT '3',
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
CREATE INDEX IF NOT EXISTS idx_op_industria_metales_estado ON operaciones_industria_metales(estado);
CREATE INDEX IF NOT EXISTS idx_op_industria_metales_tipo ON operaciones_industria_metales(tipo_operacion);

CREATE TABLE IF NOT EXISTS lineas_industria_metales (
    linea_id          VARCHAR(50) PRIMARY KEY,
    operacion_id      VARCHAR(50) NOT NULL REFERENCES operaciones_industria_metales(operacion_id),
    concepto          VARCHAR(255) NOT NULL,
    cantidad_centimos BIGINT NOT NULL DEFAULT 0,
    precio_unitario_centimos BIGINT NOT NULL DEFAULT 0,
    tipo_iva_centimos BIGINT NOT NULL DEFAULT 0,
    creado_en         TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
CREATE INDEX IF NOT EXISTS idx_lineas_industria_metales_op ON lineas_industria_metales(operacion_id);

-- ─── Otras industrias manufactureras (IAE División 4) ────────────────────

CREATE TABLE IF NOT EXISTS operaciones_otras_manufactureras (
    operacion_id           VARCHAR(50) PRIMARY KEY,
    nombre                 VARCHAR(255) NOT NULL,
    subdominio_iae_codigo  VARCHAR(5) NOT NULL DEFAULT '4',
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
CREATE INDEX IF NOT EXISTS idx_op_otras_manufactureras_estado ON operaciones_otras_manufactureras(estado);
CREATE INDEX IF NOT EXISTS idx_op_otras_manufactureras_tipo ON operaciones_otras_manufactureras(tipo_operacion);

CREATE TABLE IF NOT EXISTS lineas_otras_manufactureras (
    linea_id          VARCHAR(50) PRIMARY KEY,
    operacion_id      VARCHAR(50) NOT NULL REFERENCES operaciones_otras_manufactureras(operacion_id),
    concepto          VARCHAR(255) NOT NULL,
    cantidad_centimos BIGINT NOT NULL DEFAULT 0,
    precio_unitario_centimos BIGINT NOT NULL DEFAULT 0,
    tipo_iva_centimos BIGINT NOT NULL DEFAULT 0,
    creado_en         TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
CREATE INDEX IF NOT EXISTS idx_lineas_otras_manufactureras_op ON lineas_otras_manufactureras(operacion_id);

-- ─── Instituciones financieras, seguros, servicios y alquileres (IAE Div 8)

CREATE TABLE IF NOT EXISTS operaciones_finanzas (
    operacion_id           VARCHAR(50) PRIMARY KEY,
    nombre                 VARCHAR(255) NOT NULL,
    subdominio_iae_codigo  VARCHAR(5) NOT NULL DEFAULT '8',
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
CREATE INDEX IF NOT EXISTS idx_op_finanzas_estado ON operaciones_finanzas(estado);
CREATE INDEX IF NOT EXISTS idx_op_finanzas_tipo ON operaciones_finanzas(tipo_operacion);

CREATE TABLE IF NOT EXISTS lineas_finanzas (
    linea_id          VARCHAR(50) PRIMARY KEY,
    operacion_id      VARCHAR(50) NOT NULL REFERENCES operaciones_finanzas(operacion_id),
    concepto          VARCHAR(255) NOT NULL,
    cantidad_centimos BIGINT NOT NULL DEFAULT 0,
    precio_unitario_centimos BIGINT NOT NULL DEFAULT 0,
    tipo_iva_centimos BIGINT NOT NULL DEFAULT 0,
    creado_en         TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
CREATE INDEX IF NOT EXISTS idx_lineas_finanzas_op ON lineas_finanzas(operacion_id);

-- ─── Otros servicios (IAE División 9) ───────────────────────────────────

CREATE TABLE IF NOT EXISTS operaciones_otros_servicios (
    operacion_id           VARCHAR(50) PRIMARY KEY,
    nombre                 VARCHAR(255) NOT NULL,
    subdominio_iae_codigo  VARCHAR(5) NOT NULL DEFAULT '9',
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
CREATE INDEX IF NOT EXISTS idx_op_otros_servicios_estado ON operaciones_otros_servicios(estado);
CREATE INDEX IF NOT EXISTS idx_op_otros_servicios_tipo ON operaciones_otros_servicios(tipo_operacion);

CREATE TABLE IF NOT EXISTS lineas_otros_servicios (
    linea_id          VARCHAR(50) PRIMARY KEY,
    operacion_id      VARCHAR(50) NOT NULL REFERENCES operaciones_otros_servicios(operacion_id),
    concepto          VARCHAR(255) NOT NULL,
    cantidad_centimos BIGINT NOT NULL DEFAULT 0,
    precio_unitario_centimos BIGINT NOT NULL DEFAULT 0,
    tipo_iva_centimos BIGINT NOT NULL DEFAULT 0,
    creado_en         TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
CREATE INDEX IF NOT EXISTS idx_lineas_otros_servicios_op ON lineas_otros_servicios(operacion_id);

COMMENT ON TABLE operaciones_ganaderia IS 'Operaciones del dominio ganadería independiente (IAE División 0) con contabilidad PGC.';
COMMENT ON TABLE operaciones_energia IS 'Operaciones del dominio energía y agua (IAE División 1) con contabilidad PGC.';
COMMENT ON TABLE operaciones_industria_quimica IS 'Operaciones del dominio industria química (IAE División 2) con contabilidad PGC.';
COMMENT ON TABLE operaciones_industria_metales IS 'Operaciones del dominio industrias de metales (IAE División 3) con contabilidad PGC.';
COMMENT ON TABLE operaciones_otras_manufactureras IS 'Operaciones del dominio otras manufactureras (IAE División 4) con contabilidad PGC.';
COMMENT ON TABLE operaciones_finanzas IS 'Operaciones del dominio finanzas y seguros (IAE División 8) con contabilidad PGC.';
COMMENT ON TABLE operaciones_otros_servicios IS 'Operaciones del dominio otros servicios (IAE División 9) con contabilidad PGC.';
