-- Fase 10: tablas de programación por camino crítico (CPM/PERT).
-- Tablas de actividades programadas, prelaciones entre actividades e hitos.
-- Vinculan con la actividad contable existente (obra, servicio, proyecto)
-- para correlacionar programación con presupuesto, mediciones y certificados.

-- ─── Actividad programada ──────────────────────────────────────────────────

CREATE TABLE IF NOT EXISTS actividad_programada (
    actividad_id           VARCHAR(50) PRIMARY KEY,
    nombre                 VARCHAR(255) NOT NULL,
    tipo_actividad         VARCHAR(50) NOT NULL DEFAULT 'servicio',
    subdominio_iae_codigo  VARCHAR(5) NOT NULL DEFAULT '0',
    duracion_horas         BIGINT,
    duracion_unidad        VARCHAR(20) NOT NULL DEFAULT 'DIAS',
    fecha_inicio_plan      DATE,
    fecha_fin_plan         DATE,
    fecha_inicio_real      DATE,
    fecha_fin_real         DATE,
    estado                 VARCHAR(30) NOT NULL DEFAULT 'PROPUESTA',
    prioridad              BIGINT NOT NULL DEFAULT 0,
    es_critico             BOOLEAN NOT NULL DEFAULT FALSE,
    holgura_total          BIGINT NOT NULL DEFAULT 0,
    holgura_libre          BIGINT NOT NULL DEFAULT 0,
    fecha_inicio_temprano  DATE,
    fecha_fin_temprano     DATE,
    fecha_inicio_tardio    DATE,
    fecha_fin_tardia       DATE,
    observaciones          VARCHAR(500),
    creado_en              TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
CREATE INDEX IF NOT EXISTS idx_act_prog_estado ON actividad_programada(estado);
CREATE INDEX IF NOT EXISTS idx_act_prog_iaesub ON actividad_programada(subdominio_iae_codigo);
CREATE INDEX IF NOT EXISTS idx_act_prog_critico ON actividad_programada(es_critico);

COMMENT ON TABLE actividad_programada IS 'Actividades programadas para cálculo de camino crítico (CPM/PERT).';
COMMENT ON COLUMN actividad_programada.es_critico IS 'True si la actividad está en el camino crítico (holgura total = 0).';
COMMENT ON COLUMN actividad_programada.holgura_total IS 'Holgura total en horas (tiempo que puede retrasarse sin retrasar el proyecto).';
COMMENT ON COLUMN actividad_programada.holgura_libre IS 'Holgura libre en horas (tiempo que puede retrasarse sin retrasar el sucesor inmediato).';

-- ─── Prelaciones / dependencias entre actividades ──────────────────────────

CREATE TABLE IF NOT EXISTS precedencia_actividad (
    prelacion_id             VARCHAR(50) PRIMARY KEY,
    actividad_origen_id      VARCHAR(50) NOT NULL REFERENCES actividad_programada(actividad_id),
    actividad_destino_id     VARCHAR(50) NOT NULL REFERENCES actividad_programada(actividad_id),
    tipo_prelacion           VARCHAR(10) NOT NULL DEFAULT 'FS', -- FS, SS, FF, SF
    retardo_horas            BIGINT NOT NULL DEFAULT 0,
    porcentaje_superposicion BIGINT NOT NULL DEFAULT 0,
    obligatoria              BOOLEAN NOT NULL DEFAULT TRUE,
    creado_en                TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
CREATE INDEX IF NOT EXISTS idx_prec_origen ON precedencia_actividad(actividad_origen_id);
CREATE INDEX IF NOT EXISTS idx_prec_destino ON precedencia_actividad(actividad_destino_id);

COMMENT ON TABLE precedencia_actividad IS 'Dependencias entre actividades (grafo dirigido acíclico para CPM).';
COMMENT ON COLUMN precedencia_actividad.tipo_prelacion IS 'FS=finish-to-start, SS=start-to-start, FF=finish-to-finish, SF=start-to-finish.';
COMMENT ON COLUMN precedencia_actividad.obligatoria IS 'True si es punto obligado de paso, False si es preferente.';

-- ─── Hitos / puntos obligados de paso ──────────────────────────────────────

CREATE TABLE IF NOT EXISTS hito (
    hito_id             VARCHAR(50) PRIMARY KEY,
    nombre              VARCHAR(255) NOT NULL,
    actividad_id        VARCHAR(50) REFERENCES actividad_programada(actividad_id),
    tipo                VARCHAR(30) NOT NULL DEFAULT 'REVISION', -- INICIO, REVISION, ENTREGA, APROBACION, CIERRE
    fecha_planificada   DATE,
    fecha_real          DATE,
    critico             BOOLEAN NOT NULL DEFAULT FALSE,
    creado_en           TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
CREATE INDEX IF NOT EXISTS idx_hito_actividad ON hito(actividad_id);
CREATE INDEX IF NOT EXISTS idx_hito_fecha_plan ON hito(fecha_planificada);
CREATE INDEX IF NOT EXISTS idx_hito_critico ON hito(critico);

COMMENT ON TABLE hito IS 'Hitos o puntos obligados de paso del proyecto.';
COMMENT ON COLUMN hito.critico IS 'True si el hito es crítico para el camino crítico del proyecto.';
