-- Fase 10: Tablas SISIC — Organización, Proyecto, Clasificación 8 niveles, Medición parametrizada.
-- Extiende la gestión de obras/presupuestos/mediciones con jerarquía organizativa,
-- clasificación de conceptos de 8 niveles y mediciones parametrizadas.

-- ─── Proyecto ───────────────────────────────────────────────────────────────

CREATE TABLE IF NOT EXISTS tipos_proyecto (
    tipo_proyecto_id   VARCHAR(50) PRIMARY KEY,
    descripcion        VARCHAR(255) NOT NULL,
    orden              INT NOT NULL DEFAULT 0,
    activo             BOOLEAN NOT NULL DEFAULT TRUE,
    creado_en          TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS proyectos (
    proyecto_id           VARCHAR(50) PRIMARY KEY,
    nombre                VARCHAR(255) NOT NULL,
    tipo_proyecto_id      VARCHAR(50) NOT NULL REFERENCES tipos_proyecto(tipo_proyecto_id),
    cliente_id            VARCHAR(50),
    fecha_inicio          DATE,
    fecha_fin_prevista    DATE,
    fecha_fin_real        DATE,
    costes_indirectos     NUMERIC(6,4) NOT NULL DEFAULT 0,
    gastos_generales      NUMERIC(6,4) NOT NULL DEFAULT 0,
    beneficio_industrial  NUMERIC(6,4) NOT NULL DEFAULT 0,
    iva                   NUMERIC(6,4) NOT NULL DEFAULT 0,
    estado                VARCHAR(30) NOT NULL DEFAULT 'ACTIVO',
    observaciones         VARCHAR(500),
    creado_en             TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
CREATE INDEX IF NOT EXISTS idx_proyectos_estado ON proyectos(estado);
CREATE INDEX IF NOT EXISTS idx_proyectos_tipo ON proyectos(tipo_proyecto_id);

CREATE TABLE IF NOT EXISTS proyectos_version (
    version_id         VARCHAR(50) PRIMARY KEY,
    proyecto_id        VARCHAR(50) NOT NULL REFERENCES proyectos(proyecto_id),
    tipo_version_id    VARCHAR(50) NOT NULL,
    descripcion_corta  VARCHAR(255) NOT NULL,
    descripcion_larga  VARCHAR(1000),
    fecha_proyecto     DATE,
    ambito_estudio     VARCHAR(500),
    afecta_a           VARCHAR(500),
    activo             BOOLEAN NOT NULL DEFAULT TRUE,
    creado_en          TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
CREATE INDEX IF NOT EXISTS idx_proy_version_proy ON proyectos_version(proyecto_id);

CREATE TABLE IF NOT EXISTS proyectos_obra (
    proyecto_id  VARCHAR(50) NOT NULL REFERENCES proyectos(proyecto_id),
    obra_id      VARCHAR(50) NOT NULL,
    orden        INT NOT NULL DEFAULT 0,
    activo       BOOLEAN NOT NULL DEFAULT TRUE,
    PRIMARY KEY (proyecto_id, obra_id),
    creado_en    TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
CREATE INDEX IF NOT EXISTS idx_proy_obra_obra ON proyectos_obra(obra_id);

-- ─── Organización: Grupo → Central → Departamento → División → Área → Delegación

CREATE TABLE IF NOT EXISTS org_grupos (
    grupo_id    VARCHAR(50) PRIMARY KEY,
    nombre      VARCHAR(255) NOT NULL,
    composicion VARCHAR(500),
    activo      BOOLEAN NOT NULL DEFAULT TRUE,
    creado_en   TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS org_centrals (
    central_id   VARCHAR(50) PRIMARY KEY,
    grupo_id     VARCHAR(50) NOT NULL REFERENCES org_grupos(grupo_id),
    nombre       VARCHAR(255) NOT NULL,
    id_dom_emp   VARCHAR(50),
    activo       BOOLEAN NOT NULL DEFAULT TRUE,
    creado_en    TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
CREATE INDEX IF NOT EXISTS idx_org_central_grupo ON org_centrals(grupo_id);

CREATE TABLE IF NOT EXISTS org_departamentos (
    departamento_id VARCHAR(50) PRIMARY KEY,
    central_id      VARCHAR(50) NOT NULL REFERENCES org_centrals(central_id),
    nombre          VARCHAR(255) NOT NULL,
    orden           INT NOT NULL DEFAULT 0,
    activo          BOOLEAN NOT NULL DEFAULT TRUE,
    creado_en       TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
CREATE INDEX IF NOT EXISTS idx_org_depto_central ON org_departamentos(central_id);

CREATE TABLE IF NOT EXISTS org_divisiones (
    division_id     VARCHAR(50) PRIMARY KEY,
    departamento_id VARCHAR(50) NOT NULL REFERENCES org_departamentos(departamento_id),
    nombre          VARCHAR(255) NOT NULL,
    activo          BOOLEAN NOT NULL DEFAULT TRUE,
    creado_en       TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
CREATE INDEX IF NOT EXISTS idx_org_div_depto ON org_divisiones(departamento_id);

CREATE TABLE IF NOT EXISTS org_areas (
    area_id      VARCHAR(50) PRIMARY KEY,
    division_id  VARCHAR(50) NOT NULL REFERENCES org_divisiones(division_id),
    nombre       VARCHAR(255) NOT NULL,
    activo       BOOLEAN NOT NULL DEFAULT TRUE,
    creado_en    TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
CREATE INDEX IF NOT EXISTS idx_org_area_div ON org_areas(division_id);

CREATE TABLE IF NOT EXISTS org_delegaciones (
    delegacion_id   VARCHAR(50) PRIMARY KEY,
    departamento_id VARCHAR(50) NOT NULL REFERENCES org_departamentos(departamento_id),
    id_dom_per_jur  VARCHAR(50),
    nombre          VARCHAR(255) NOT NULL,
    activo          BOOLEAN NOT NULL DEFAULT TRUE,
    creado_en       TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
CREATE INDEX IF NOT EXISTS idx_org_deleg_depto ON org_delegaciones(departamento_id);

CREATE TABLE IF NOT EXISTS org_grupos_obra (
    grupo_obra_id  VARCHAR(50) PRIMARY KEY,
    delegacion_id  VARCHAR(50) NOT NULL REFERENCES org_delegaciones(delegacion_id),
    nombre         VARCHAR(255) NOT NULL,
    activo         BOOLEAN NOT NULL DEFAULT TRUE,
    creado_en      TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
CREATE INDEX IF NOT EXISTS idx_org_grupo_obra_deleg ON org_grupos_obra(delegacion_id);

CREATE TABLE IF NOT EXISTS org_puestos_trabajo (
    puesto_trabajo_id VARCHAR(50) PRIMARY KEY,
    id_dom_per_jur    VARCHAR(50) NOT NULL,
    id_fil_per_fis    VARCHAR(50) NOT NULL,
    cargo             VARCHAR(255) NOT NULL,
    telefono_directo  VARCHAR(50),
    fax_particular    VARCHAR(50),
    telefono_movil    VARCHAR(50),
    activo            BOOLEAN NOT NULL DEFAULT TRUE,
    creado_en         TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS org_obra_organizacion (
    obra_organizacion_id VARCHAR(50) PRIMARY KEY,
    obra_id              VARCHAR(50) NOT NULL,
    area_id              VARCHAR(50) REFERENCES org_areas(area_id),
    grupo_obra_id        VARCHAR(50) REFERENCES org_grupos_obra(grupo_obra_id),
    creado_en            TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
CREATE INDEX IF NOT EXISTS idx_org_obra_org_obra ON org_obra_organizacion(obra_id);
CREATE INDEX IF NOT EXISTS idx_org_obra_org_area ON org_obra_organizacion(area_id);
CREATE INDEX IF NOT EXISTS idx_org_obra_org_grupo ON org_obra_organizacion(grupo_obra_id);

-- ─── Clasificación jerárquica de conceptos 8 niveles (N0 → N7)

CREATE TABLE IF NOT EXISTS clasificacion_nivel0 (
    id_reg    INT PRIMARY KEY,
    descripcion VARCHAR(255) NOT NULL,
    clase     INT NOT NULL DEFAULT 0,
    activo    BOOLEAN NOT NULL DEFAULT TRUE
);

CREATE TABLE IF NOT EXISTS clasificacion_nivel1 (
    id_reg     INT PRIMARY KEY,
    id_reg_n0  INT NOT NULL REFERENCES clasificacion_nivel0(id_reg),
    descripcion VARCHAR(255) NOT NULL,
    clase      INT NOT NULL DEFAULT 0,
    activo     BOOLEAN NOT NULL DEFAULT TRUE
);
CREATE INDEX IF NOT EXISTS idx_clasif_n1_n0 ON clasificacion_nivel1(id_reg_n0);

CREATE TABLE IF NOT EXISTS clasificacion_nivel2 (
    id_reg     INT PRIMARY KEY,
    id_reg_n1  INT NOT NULL REFERENCES clasificacion_nivel1(id_reg),
    descripcion VARCHAR(255) NOT NULL,
    clase      INT NOT NULL DEFAULT 0,
    activo     BOOLEAN NOT NULL DEFAULT TRUE
);
CREATE INDEX IF NOT EXISTS idx_clasif_n2_n1 ON clasificacion_nivel2(id_reg_n1);

CREATE TABLE IF NOT EXISTS clasificacion_nivel3 (
    id_reg     INT PRIMARY KEY,
    id_reg_n2  INT NOT NULL REFERENCES clasificacion_nivel2(id_reg),
    descripcion VARCHAR(255) NOT NULL,
    clase      INT NOT NULL DEFAULT 0,
    activo     BOOLEAN NOT NULL DEFAULT TRUE
);
CREATE INDEX IF NOT EXISTS idx_clasif_n3_n2 ON clasificacion_nivel3(id_reg_n2);

CREATE TABLE IF NOT EXISTS clasificacion_nivel4 (
    id_reg     INT PRIMARY KEY,
    id_reg_n3  INT NOT NULL REFERENCES clasificacion_nivel3(id_reg),
    descripcion VARCHAR(255) NOT NULL,
    clase      INT NOT NULL DEFAULT 0,
    activo     BOOLEAN NOT NULL DEFAULT TRUE
);
CREATE INDEX IF NOT EXISTS idx_clasif_n4_n3 ON clasificacion_nivel4(id_reg_n3);

CREATE TABLE IF NOT EXISTS clasificacion_nivel5 (
    id_reg     INT PRIMARY KEY,
    id_reg_n4  INT NOT NULL REFERENCES clasificacion_nivel4(id_reg),
    descripcion VARCHAR(255) NOT NULL,
    clase      INT NOT NULL DEFAULT 0,
    activo     BOOLEAN NOT NULL DEFAULT TRUE
);
CREATE INDEX IF NOT EXISTS idx_clasif_n5_n4 ON clasificacion_nivel5(id_reg_n4);

CREATE TABLE IF NOT EXISTS clasificacion_nivel6 (
    id_reg     INT PRIMARY KEY,
    id_reg_n5  INT NOT NULL REFERENCES clasificacion_nivel5(id_reg),
    descripcion VARCHAR(255) NOT NULL,
    clase      INT NOT NULL DEFAULT 0,
    activo     BOOLEAN NOT NULL DEFAULT TRUE
);
CREATE INDEX IF NOT EXISTS idx_clasif_n6_n5 ON clasificacion_nivel6(id_reg_n5);

CREATE TABLE IF NOT EXISTS clasificacion_nivel7 (
    id_reg     INT PRIMARY KEY,
    id_reg_n6  INT NOT NULL REFERENCES clasificacion_nivel6(id_reg),
    descripcion VARCHAR(255) NOT NULL,
    clase      INT NOT NULL DEFAULT 0,
    activo     BOOLEAN NOT NULL DEFAULT TRUE
);
CREATE INDEX IF NOT EXISTS idx_clasif_n7_n6 ON clasificacion_nivel7(id_reg_n6);

CREATE TABLE IF NOT EXISTS clasificacion_concepto (
    entidad_id   VARCHAR(100) NOT NULL,
    tipo_entidad VARCHAR(50) NOT NULL,
    id_nivel0    INT REFERENCES clasificacion_nivel0(id_reg),
    id_nivel1    INT REFERENCES clasificacion_nivel1(id_reg),
    id_nivel2    INT REFERENCES clasificacion_nivel2(id_reg),
    id_nivel3    INT REFERENCES clasificacion_nivel3(id_reg),
    id_nivel4    INT REFERENCES clasificacion_nivel4(id_reg),
    id_nivel5    INT REFERENCES clasificacion_nivel5(id_reg),
    id_nivel6    INT REFERENCES clasificacion_nivel6(id_reg),
    id_nivel7    INT REFERENCES clasificacion_nivel7(id_reg),
    PRIMARY KEY (entidad_id, tipo_entidad),
    creado_en    TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
CREATE INDEX IF NOT EXISTS idx_clasif_concepto_tipo ON clasificacion_concepto(tipo_entidad);
CREATE INDEX IF NOT EXISTS idx_clasif_concepto_n0 ON clasificacion_concepto(id_nivel0);
CREATE INDEX IF NOT EXISTS idx_clasif_concepto_n1 ON clasificacion_concepto(id_nivel1);
CREATE INDEX IF NOT EXISTS idx_clasif_concepto_n2 ON clasificacion_concepto(id_nivel2);
CREATE INDEX IF NOT EXISTS idx_clasif_concepto_n3 ON clasificacion_concepto(id_nivel3);
CREATE INDEX IF NOT EXISTS idx_clasif_concepto_n4 ON clasificacion_concepto(id_nivel4);
CREATE INDEX IF NOT EXISTS idx_clasif_concepto_n5 ON clasificacion_concepto(id_nivel5);
CREATE INDEX IF NOT EXISTS idx_clasif_concepto_n6 ON clasificacion_concepto(id_nivel6);
CREATE INDEX IF NOT EXISTS idx_clasif_concepto_n7 ON clasificacion_concepto(id_nivel7);

-- ─── Medición parametrizada — tipos y mediciones con parámetros múltiples

CREATE TABLE IF NOT EXISTS tipos_medicion (
    tipo_medicion_id   VARCHAR(50) PRIMARY KEY,
    descripcion        VARCHAR(255) NOT NULL,
    tipo_medicion_n1   VARCHAR(100) NOT NULL,
    tipo_medicion_n2   VARCHAR(100) NOT NULL,
    formula            VARCHAR(500),
    parametros         JSONB,
    activo             BOOLEAN NOT NULL DEFAULT TRUE,
    creado_en          TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS mediciones_parametrizadas (
    medicion_id             VARCHAR(50) PRIMARY KEY,
    obra_id                 VARCHAR(50) NOT NULL,
    partida_id              VARCHAR(50) NOT NULL,
    tipo_medicion_id        VARCHAR(50) NOT NULL REFERENCES tipos_medicion(tipo_medicion_id),
    fecha_medicion          DATE NOT NULL,
    cantidad_base_centimos  BIGINT NOT NULL DEFAULT 0,
    valor_parametro_1       NUMERIC(15,4),
    valor_parametro_2       NUMERIC(15,4),
    valor_parametro_3       NUMERIC(15,4),
    valor_parametro_4       NUMERIC(15,4),
    valor_parametro_5       NUMERIC(15,4),
    valor_parametro_6       NUMERIC(15,4),
    valor_parametro_7       NUMERIC(15,4),
    valor_parametro_8       NUMERIC(15,4),
    valor_parametro_9       NUMERIC(15,4),
    estado                  VARCHAR(30) NOT NULL DEFAULT 'BORRADOR',
    observaciones           VARCHAR(500),
    creado_en               TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
CREATE INDEX IF NOT EXISTS idx_med_param_obra ON mediciones_parametrizadas(obra_id);
CREATE INDEX IF NOT EXISTS idx_med_param_partida ON mediciones_parametrizadas(partida_id);
CREATE INDEX IF NOT EXISTS idx_med_param_tipo ON mediciones_parametrizadas(tipo_medicion_id);
CREATE INDEX IF NOT EXISTS idx_med_param_estado ON mediciones_parametrizadas(estado);

-- ─── Vinculación analítica: asiento contable → partida → obra

CREATE TABLE IF NOT EXISTS asiento_partida_obra (
    asiento_indice INT NOT NULL,
    empresa_id     VARCHAR(50) NOT NULL,
    partida_id     VARCHAR(50) NOT NULL,
    obra_id        VARCHAR(50) NOT NULL,
    proyecto_id    VARCHAR(50),
    importe_base_centimos BIGINT NOT NULL DEFAULT 0,
    importe_iva_centimos  BIGINT NOT NULL DEFAULT 0,
    fecha_contable DATE NOT NULL,
    PRIMARY KEY (asiento_indice, empresa_id, partida_id, obra_id),
    creado_en      TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
CREATE INDEX IF NOT EXISTS idx_asiento_partida_obra_obra ON asiento_partida_obra(obra_id);
CREATE INDEX IF NOT EXISTS idx_asiento_partida_obra_partida ON asiento_partida_obra(partida_id);
CREATE INDEX IF NOT EXISTS idx_asiento_partida_obra_proyecto ON asiento_partida_obra(proyecto_id);

COMMENT ON TABLE tipos_proyecto IS 'Tipos de proyecto (SISIC E0TipoProyecto).';
COMMENT ON TABLE proyectos IS 'Proyectos que agrupan obras (SISIC E1Proyecto).';
COMMENT ON TABLE proyectos_version IS 'Versiones de proyecto (SISIC E2ProyectoVersión / EDProyecto-Versión).';
COMMENT ON TABLE proyectos_obra IS 'Vinculación Proyecto → Obra.';
COMMENT ON TABLE org_grupos IS 'Grupos de empresas (SISIC AA0Grupo).';
COMMENT ON TABLE org_centrals IS 'Centrales contables/operativas (SISIC AA1Central).';
COMMENT ON TABLE org_departamentos IS 'Departamentos dentro de una central (SISIC AA2Departamento).';
COMMENT ON TABLE org_divisiones IS 'Divisiones dentro de un departamento (SISIC AA3División).';
COMMENT ON TABLE org_areas IS 'Áreas dentro de una división (SISIC AA4Área).';
COMMENT ON TABLE org_delegaciones IS 'Delegaciones dentro de un departamento (SISIC AB1Delegación).';
COMMENT ON TABLE org_grupos_obra IS 'Grupos de obras dentro de una delegación (SISIC AB2GrupoObra).';
COMMENT ON TABLE org_puestos_trabajo IS 'Puestos de trabajo jerarquizados (SISIC AB0PuestoTrabajo).';
COMMENT ON TABLE org_obra_organizacion IS 'Vinculación Obra ← Área ← GrupoObra (SISIC CA0Obra-Organización).';
COMMENT ON TABLE clasificacion_nivel0 IS 'Nivel 0 de clasificación de conceptos (raíz).';
COMMENT ON TABLE clasificacion_concepto IS 'Asignación de entidad a ruta de clasificación N0→N7.';
COMMENT ON TABLE tipos_medicion IS 'Tipos de medición con fórmulas (SISIC 0404).';
COMMENT ON TABLE mediciones_parametrizadas IS 'Mediciones con parámetros múltiples (SISIC 0405).';
COMMENT ON TABLE asiento_partida_obra IS 'Vinculación analítica asiento contable → partida → obra → proyecto.';
