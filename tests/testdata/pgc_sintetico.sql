CREATE TABLE IF NOT EXISTS pgc_cuenta (
    id INTEGER PRIMARY KEY,
    grupo INTEGER NOT NULL,
    cuenta VARCHAR(20) NOT NULL,
    descripcion TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS pgc_texto (
    id INTEGER PRIMARY KEY,
    jerarquia VARCHAR(50),
    n_pg INTEGER,
    n_linea INTEGER,
    texto TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS pgc_jerarquia (
    nivel VARCHAR(20) NOT NULL,
    id INTEGER NOT NULL,
    codigo VARCHAR(20) NOT NULL,
    nombre VARCHAR(255) NOT NULL,
    grupo INTEGER,
    tipo_registro VARCHAR(20) NOT NULL DEFAULT 'cuenta',
    PRIMARY KEY (nivel, id)
);

CREATE TABLE IF NOT EXISTS pgc_jerarquia_relacion (
    origen_nivel VARCHAR(20) NOT NULL,
    origen_id INTEGER NOT NULL,
    campo_origen VARCHAR(30) NOT NULL,
    destino_nivel VARCHAR(20) NOT NULL,
    destino_id INTEGER NOT NULL,
    metodo VARCHAR(30) NOT NULL,
    PRIMARY KEY (origen_nivel, origen_id, campo_origen)
);

DELETE FROM pgc_cuenta WHERE id > 906;
INSERT INTO pgc_cuenta (id, grupo, cuenta, descripcion)
SELECT
    g,
    1,
    CASE
        WHEN g = 1 THEN '10'
        WHEN g = 2 THEN '10000'
        WHEN g = 3 THEN '572'
        WHEN g = 4 THEN '705'
        WHEN g = 5 THEN '640'
        WHEN g = 6 THEN '629'
        WHEN g = 7 THEN '555'
        WHEN g = 8 THEN '708'
        WHEN g = 9 THEN '608'
        WHEN g = 10 THEN '472'
        WHEN g = 11 THEN '473'
        WHEN g = 12 THEN '4751'
        ELSE lpad((100000 + g)::text, 6, '0')
    END,
    CASE
        WHEN g = 1 THEN 'CAPITAL SINTÉTICO'
        WHEN g = 3 THEN 'BANCOS SINTÉTICOS'
        WHEN g = 4 THEN 'PRESTACIÓN DE SERVICIOS SINTÉTICA'
        WHEN g = 5 THEN 'SUELDOS Y SALARIOS SINTÉTICOS'
        WHEN g = 6 THEN 'OTROS SERVICIOS SINTÉTICOS'
        WHEN g = 7 THEN 'PARTIDAS PENDIENTES DE APLICACIÓN SINTÉTICAS'
        WHEN g = 906 THEN '9. HEADER SINTÉTICO'
        ELSE 'CUENTA PGC SINTÉTICA ' || g
    END
FROM generate_series(1, 906) AS g
ON CONFLICT (id) DO UPDATE
SET grupo = EXCLUDED.grupo,
    cuenta = EXCLUDED.cuenta,
    descripcion = EXCLUDED.descripcion;

DELETE FROM pgc_texto WHERE id > 3251;
INSERT INTO pgc_texto (id, jerarquia, n_pg, n_linea, texto)
SELECT
    g,
    'sintetico',
    1,
    g,
    CASE
        WHEN g = 1 THEN 'MARCO CONCEPTUAL SINTÉTICO'
        ELSE 'PÁRRAFO PGC SINTÉTICO ' || g
    END
FROM generate_series(1, 3251) AS g
ON CONFLICT (id) DO UPDATE
SET jerarquia = EXCLUDED.jerarquia,
    n_pg = EXCLUDED.n_pg,
    n_linea = EXCLUDED.n_linea,
    texto = EXCLUDED.texto;

DELETE FROM pgc_jerarquia
WHERE nivel NOT IN ('nivel1', 'nivel2', 'nivel3', 'nivel4', 'nivel5', 'nivel6')
   OR (nivel = 'nivel1' AND id > 77)
   OR (nivel = 'nivel2' AND id > 416)
   OR (nivel = 'nivel3' AND id > 397)
   OR (nivel = 'nivel4' AND id > 10)
   OR (nivel = 'nivel5' AND id > 12)
   OR (nivel = 'nivel6' AND id > 11);

INSERT INTO pgc_jerarquia (nivel, id, codigo, nombre, grupo, tipo_registro)
SELECT 'nivel1', g, lpad(g::text, 2, '0'), 'Actividad sintética nivel 1 ' || g, g, 'cuenta'
FROM generate_series(1, 77) AS g
ON CONFLICT (nivel, id) DO UPDATE
SET codigo = EXCLUDED.codigo,
    nombre = EXCLUDED.nombre,
    grupo = EXCLUDED.grupo,
    tipo_registro = EXCLUDED.tipo_registro;

INSERT INTO pgc_jerarquia (nivel, id, codigo, nombre, grupo, tipo_registro)
SELECT 'nivel2', g, lpad(g::text, 3, '0'), 'Actividad sintética nivel 2 ' || g, g, 'cuenta'
FROM generate_series(1, 416) AS g
ON CONFLICT (nivel, id) DO UPDATE
SET codigo = EXCLUDED.codigo,
    nombre = EXCLUDED.nombre,
    grupo = EXCLUDED.grupo,
    tipo_registro = EXCLUDED.tipo_registro;

INSERT INTO pgc_jerarquia (nivel, id, codigo, nombre, grupo, tipo_registro)
SELECT 'nivel3', g, lpad(g::text, 3, '0'), 'Actividad sintética nivel 3 ' || g, g, 'cuenta'
FROM generate_series(1, 397) AS g
ON CONFLICT (nivel, id) DO UPDATE
SET codigo = EXCLUDED.codigo,
    nombre = EXCLUDED.nombre,
    grupo = EXCLUDED.grupo,
    tipo_registro = EXCLUDED.tipo_registro;

INSERT INTO pgc_jerarquia (nivel, id, codigo, nombre, grupo, tipo_registro)
SELECT 'nivel4', g, lpad(g::text, 4, '0'), 'Actividad sintética nivel 4 ' || g, g, 'cuenta'
FROM generate_series(1, 10) AS g
ON CONFLICT (nivel, id) DO UPDATE
SET codigo = EXCLUDED.codigo,
    nombre = EXCLUDED.nombre,
    grupo = EXCLUDED.grupo,
    tipo_registro = EXCLUDED.tipo_registro;

INSERT INTO pgc_jerarquia (nivel, id, codigo, nombre, grupo, tipo_registro)
SELECT 'nivel5', g, lpad(g::text, 5, '0'), 'Actividad sintética nivel 5 ' || g, g, 'cuenta'
FROM generate_series(1, 12) AS g
ON CONFLICT (nivel, id) DO UPDATE
SET codigo = EXCLUDED.codigo,
    nombre = EXCLUDED.nombre,
    grupo = EXCLUDED.grupo,
    tipo_registro = EXCLUDED.tipo_registro;

INSERT INTO pgc_jerarquia (nivel, id, codigo, nombre, grupo, tipo_registro)
SELECT 'nivel6', g, lpad(g::text, 6, '0'), 'Actividad sintética nivel 6 ' || g, g, 'cuenta'
FROM generate_series(1, 11) AS g
ON CONFLICT (nivel, id) DO UPDATE
SET codigo = EXCLUDED.codigo,
    nombre = EXCLUDED.nombre,
    grupo = EXCLUDED.grupo,
    tipo_registro = EXCLUDED.tipo_registro;

DELETE FROM pgc_jerarquia_relacion;
INSERT INTO pgc_jerarquia_relacion
    (origen_nivel, origen_id, campo_origen, destino_nivel, destino_id, metodo)
SELECT
    'nivel3',
    ((g - 1) % 397) + 1,
    'campo_' || g,
    'nivel4',
    ((g - 1) % 10) + 1,
    'sintetico'
FROM generate_series(1, 823) AS g;
