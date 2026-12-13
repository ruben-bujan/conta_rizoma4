-- Fase 6: tablas de negocio de comercio y transporte (IAE División 6 y 7).
-- Establecimientos, pedidos, líneas de pedido, albaranes (comercio).
-- Vehículos, conductores, rutas, fletes (transporte).

-- ─── Comercio ─────────────────────────────────────────────────────────────

CREATE TABLE IF NOT EXISTS establecimientos (
    establecimiento_id  VARCHAR(50) PRIMARY KEY,
    nombre              VARCHAR(255) NOT NULL,
    direccion           VARCHAR(255),
    municipio           VARCHAR(100),
    codigo_postal       VARCHAR(10),
    activo              BOOLEAN NOT NULL DEFAULT TRUE,
    subdominio_iae_codigo VARCHAR(5) NOT NULL DEFAULT '6',
    creado_en           TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
CREATE INDEX IF NOT EXISTS idx_establecimientos_activo ON establecimientos(activo);

CREATE TABLE IF NOT EXISTS pedidos (
    pedido_id        VARCHAR(50) PRIMARY KEY,
    establecimiento_id VARCHAR(50) NOT NULL REFERENCES establecimientos(establecimiento_id),
    tercero_id       VARCHAR(50) NOT NULL,
    tipo             VARCHAR(10) NOT NULL CHECK (tipo IN ('VENTA', 'COMPRA')),
    fecha_pedido     DATE NOT NULL,
    estado           VARCHAR(30) NOT NULL DEFAULT 'BORRADOR',
    observaciones    VARCHAR(500),
    creado_en        TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
CREATE INDEX IF NOT EXISTS idx_pedidos_establecimiento ON pedidos(establecimiento_id);
CREATE INDEX IF NOT EXISTS idx_pedidos_tipo_estado ON pedidos(tipo, estado);

CREATE TABLE IF NOT EXISTS lineas_pedido (
    linea_id     VARCHAR(50) PRIMARY KEY,
    pedido_id    VARCHAR(50) NOT NULL REFERENCES pedidos(pedido_id),
    producto     VARCHAR(255) NOT NULL,
    cantidad     BIGINT NOT NULL DEFAULT 0,           -- centimos de unidad/cantidad
    precio_unitario BIGINT NOT NULL DEFAULT 0,         -- centimos EUR
    tipo_iva     BIGINT NOT NULL DEFAULT 2100,        -- centimos (ej. 2100 = 21%)
    creado_en    TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
CREATE INDEX IF NOT EXISTS idx_lineas_pedido ON lineas_pedido(pedido_id);

CREATE TABLE IF NOT EXISTS albaranes (
    albaran_id       VARCHAR(50) PRIMARY KEY,
    pedido_id        VARCHAR(50) NOT NULL REFERENCES pedidos(pedido_id),
    establecimiento_id VARCHAR(50) NOT NULL REFERENCES establecimientos(establecimiento_id),
    cliente_id       VARCHAR(50) NOT NULL,
    fecha_emision    DATE NOT NULL,
    importe_base     BIGINT NOT NULL DEFAULT 0,       -- centimos EUR
    tipo_iva         BIGINT NOT NULL DEFAULT 0,       -- centimos
    estado           VARCHAR(30) NOT NULL DEFAULT 'BORRADOR',
    observaciones    VARCHAR(500),
    creado_en        TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
CREATE INDEX IF NOT EXISTS idx_albaranes_pedido ON albaranes(pedido_id);
CREATE INDEX IF NOT EXISTS idx_albaranes_estado ON albaranes(estado);
CREATE UNIQUE INDEX IF NOT EXISTS ux_albaranes_pedido ON albaranes(pedido_id);

-- ─── Transporte ───────────────────────────────────────────────────────────

CREATE TABLE IF NOT EXISTS vehiculos (
    vehiculo_id     VARCHAR(50) PRIMARY KEY,
    matricula       VARCHAR(20) NOT NULL,
    marca           VARCHAR(100),
    modelo          VARCHAR(100),
    tipo            VARCHAR(50),
    activo          BOOLEAN NOT NULL DEFAULT TRUE,
    subdominio_iae_codigo VARCHAR(5) NOT NULL DEFAULT '7',
    creado_en       TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
CREATE UNIQUE INDEX IF NOT EXISTS ux_vehiculos_matricula ON vehiculos(matricula);
CREATE INDEX IF NOT EXISTS idx_vehiculos_activo ON vehiculos(activo);

CREATE TABLE IF NOT EXISTS conductores (
    conductor_id   VARCHAR(50) PRIMARY KEY,
    nombre         VARCHAR(255) NOT NULL,
    nif            VARCHAR(20),
    licencia       VARCHAR(50),
    activo         BOOLEAN NOT NULL DEFAULT TRUE,
    creado_en      TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
CREATE INDEX IF NOT EXISTS idx_conductores_activo ON conductores(activo);

CREATE TABLE IF NOT EXISTS rutas (
    ruta_id       VARCHAR(50) PRIMARY KEY,
    origen        VARCHAR(255) NOT NULL,
    destino       VARCHAR(255) NOT NULL,
    distancia_km  BIGINT,                             -- centimos de km
    activo        BOOLEAN NOT NULL DEFAULT TRUE,
    creado_en     TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
CREATE INDEX IF NOT EXISTS idx_rutas_activo ON rutas(activo);

CREATE TABLE IF NOT EXISTS fletes (
    flete_id        VARCHAR(50) PRIMARY KEY,
    vehiculo_id     VARCHAR(50) NOT NULL REFERENCES vehiculos(vehiculo_id),
    conductor_id    VARCHAR(50) NOT NULL REFERENCES conductores(conductor_id),
    ruta_id         VARCHAR(50) NOT NULL REFERENCES rutas(ruta_id),
    cliente_id      VARCHAR(50) NOT NULL,
    fecha_servicio  DATE NOT NULL,
    importe_base    BIGINT NOT NULL DEFAULT 0,       -- centimos EUR
    tipo_iva        BIGINT NOT NULL DEFAULT 0,       -- centimos
    estado          VARCHAR(30) NOT NULL DEFAULT 'BORRADOR',
    observaciones   VARCHAR(500),
    creado_en       TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
CREATE INDEX IF NOT EXISTS idx_fletes_vehiculo ON fletes(vehiculo_id);
CREATE INDEX IF NOT EXISTS idx_fletes_conductor ON fletes(conductor_id);
CREATE INDEX IF NOT EXISTS idx_fletes_estado ON fletes(estado);

COMMENT ON TABLE establecimientos IS 'Establecimientos/puntos de venta de comercio (IAE División 6).';
COMMENT ON TABLE pedidos IS 'Pedidos de venta o compra de mercaderías.';
COMMENT ON TABLE lineas_pedido IS 'Líneas de producto de un pedido.';
COMMENT ON TABLE albaranes IS 'Albaranes de entrega de venta.';
COMMENT ON TABLE vehiculos IS 'Vehículos de la flota de transporte (IAE División 7).';
COMMENT ON TABLE conductores IS 'Conductores de la empresa de transporte.';
COMMENT ON TABLE rutas IS 'Rutas de transporte entre origen y destino.';
COMMENT ON TABLE fletes IS 'Fletes/servicios de transporte prestados a clientes.';
