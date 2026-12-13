-- Fase 7: marco operativo sectorial genérico (cubre todos los subdominios IAE
-- restantes: 0 ganadería, 1 energía/agua, 2 industria química/minerales,
-- 3 industria metales/mecánica, 4 otras manufactureras, 8 finanzas/seguros,
-- 9 otros servicios). Parametrizado por subdominio_iae_codigo, por lo que da
-- servicio a cualquier sector sin tablas específicas por división.

CREATE TABLE IF NOT EXISTS unidades_operativas_sectoriales (
    unidad_id              VARCHAR(50) PRIMARY KEY,
    nombre                 VARCHAR(255) NOT NULL,
    subdominio_iae_codigo  VARCHAR(5) NOT NULL,
    direccion              VARCHAR(255),
    municipio              VARCHAR(100),
    codigo_postal          VARCHAR(10),
    activo                 BOOLEAN NOT NULL DEFAULT TRUE,
    creado_en              TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
CREATE INDEX IF NOT EXISTS idx_uos_subdominio ON unidades_operativas_sectoriales(subdominio_iae_codigo);
CREATE INDEX IF NOT EXISTS idx_uos_activo ON unidades_operativas_sectoriales(activo);

CREATE TABLE IF NOT EXISTS operaciones_sectoriales (
    operacion_id           VARCHAR(50) PRIMARY KEY,
    unidad_id              VARCHAR(50) NOT NULL REFERENCES unidades_operativas_sectoriales(unidad_id),
    tipo_operacion         VARCHAR(40) NOT NULL,  -- venta | compra | servicio | gasto | cobro | pago | etc.
    tercero_id             VARCHAR(50),
    fecha                  DATE NOT NULL,
    importe_base_centimos  BIGINT NOT NULL DEFAULT 0,
    tipo_iva_centimos      BIGINT NOT NULL DEFAULT 0,
    estado                 VARCHAR(30) NOT NULL DEFAULT 'BORRADOR',
    observaciones          VARCHAR(500),
    creado_en              TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
CREATE INDEX IF NOT EXISTS idx_ops_unidad ON operaciones_sectoriales(unidad_id);
CREATE INDEX IF NOT EXISTS idx_ops_estado ON operaciones_sectoriales(estado);
CREATE INDEX IF NOT EXISTS idx_ops_tipo ON operaciones_sectoriales(tipo_operacion);

CREATE TABLE IF NOT EXISTS lineas_operacion_sectorial (
    linea_id          VARCHAR(50) PRIMARY KEY,
    operacion_id      VARCHAR(50) NOT NULL REFERENCES operaciones_sectoriales(operacion_id),
    concepto          VARCHAR(255) NOT NULL,
    cantidad_centimos BIGINT NOT NULL DEFAULT 0,
    precio_unitario_centimos BIGINT NOT NULL DEFAULT 0,
    tipo_iva_centimos BIGINT NOT NULL DEFAULT 0,
    creado_en         TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
CREATE INDEX IF NOT EXISTS idx_los_operacion ON lineas_operacion_sectorial(operacion_id);

COMMENT ON TABLE unidades_operativas_sectoriales IS 'Unidades operativas sectoriales genéricas (cualquier subdominio IAE).';
COMMENT ON TABLE operaciones_sectoriales IS 'Operaciones de negocio sectoriales genéricas.';
COMMENT ON TABLE lineas_operacion_sectorial IS 'Líneas de concepto de una operación sectorial.';
