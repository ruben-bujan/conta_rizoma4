-- Fase 5: tablas de negocio de construcción (INCIVSA, IAE División 5).
-- Partidas de presupuesto, mediciones, certificados y subcontratas.

CREATE TABLE IF NOT EXISTS partidas_presupuesto (
    partida_id                    VARCHAR(50) PRIMARY KEY,
    obra_id                       VARCHAR(50) NOT NULL REFERENCES obras(obra_id),
    codigo_capitulo               VARCHAR(50) NOT NULL,
    descripcion                   VARCHAR(255) NOT NULL,
    unidad_medida                 VARCHAR(20) NOT NULL,
    cantidad_presupuestada        BIGINT NOT NULL DEFAULT 0,   -- centimos de unidad
    precio_unitario_presupuesto   BIGINT NOT NULL DEFAULT 0,   -- centimos
    cantidad_ejecutada            BIGINT NOT NULL DEFAULT 0,   -- centimos de unidad
    estado                        VARCHAR(30) NOT NULL DEFAULT 'PRESUPUESTADO',
    creado_en                     TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
CREATE INDEX IF NOT EXISTS idx_partidas_obra ON partidas_presupuesto(obra_id);
CREATE INDEX IF NOT EXISTS idx_partidas_codigo ON partidas_presupuesto(obra_id, codigo_capitulo);

CREATE TABLE IF NOT EXISTS mediciones (
    medicion_id       VARCHAR(50) PRIMARY KEY,
    obra_id           VARCHAR(50) NOT NULL REFERENCES obras(obra_id),
    partida_id        VARCHAR(50) NOT NULL REFERENCES partidas_presupuesto(partida_id),
    cantidad_medida   BIGINT NOT NULL DEFAULT 0,               -- c�ntimos de unidad
    fecha_medicion    DATE NOT NULL,
    estado            VARCHAR(30) NOT NULL DEFAULT 'BORRADOR',
    observaciones     VARCHAR(500),
    creado_en         TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
CREATE INDEX IF NOT EXISTS idx_mediciones_obra ON mediciones(obra_id);
CREATE INDEX IF NOT EXISTS idx_mediciones_partida ON mediciones(partida_id);

CREATE TABLE IF NOT EXISTS certificados (
    certificado_id      VARCHAR(50) PRIMARY KEY,
    obra_id             VARCHAR(50) NOT NULL REFERENCES obras(obra_id),
    numero_certificado  VARCHAR(50) NOT NULL,
    fecha_emision       DATE NOT NULL,
    importe_base        BIGINT NOT NULL DEFAULT 0,             -- c�ntimos EUR
    tipo_iva            BIGINT NOT NULL DEFAULT 0,             -- c�ntimos (ej. 2100 = 21%)
    fecha_vencimiento   DATE,
    estado              VARCHAR(30) NOT NULL DEFAULT 'BORRADOR',
    usa_cuenta_436      BOOLEAN NOT NULL DEFAULT FALSE,
    motivo_no_facturacion VARCHAR(500),
    notas               VARCHAR(1000),
    creado_en           TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
CREATE INDEX IF NOT EXISTS idx_certificados_obra ON certificados(obra_id);
CREATE UNIQUE INDEX IF NOT EXISTS ux_certificados_numero ON certificados(obra_id, numero_certificado);

CREATE TABLE IF NOT EXISTS subcontratas (
    subcontrata_id  VARCHAR(50) PRIMARY KEY,
    empresa_id      VARCHAR(50) NOT NULL,
    tercero_id      VARCHAR(50) NOT NULL,
    especialidad    VARCHAR(100) NOT NULL,
    fecha_contrato  DATE,
    activo          BOOLEAN NOT NULL DEFAULT TRUE,
    creado_en       TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
CREATE INDEX IF NOT EXISTS idx_subcontratas_empresa ON subcontratas(empresa_id);
CREATE INDEX IF NOT EXISTS idx_subcontratas_tercero ON subcontratas(tercero_id);

-- Comentarios de trazabilidad
COMMENT ON TABLE partidas_presupuesto IS 'Partidas de presupuesto de obra (modelo jerárquico INCIVSA capítulos).';
COMMENT ON TABLE mediciones IS 'Mediciones de avance de obra sobre una partida.';
COMMENT ON TABLE certificados IS 'Certificados de avance emitidos al cliente.';
COMMENT ON TABLE subcontratas IS 'Subcontratas de obra vinculadas a un tercero.';
