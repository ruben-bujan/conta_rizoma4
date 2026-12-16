-- Fase 12: limpieza de columnas legacy del esquema de partida doble.
-- Elimina columnas antiguas que ya fueron migradas a sus nombres vigentes:
--   asiento_contable.hash_anterior → hash_previo  (migración 005)
--   asiento_contable.hash_actual   → hash          (migración 005)
--   linea_asiento.descripcion      → concepto_linea (migración 005)
--
-- Solo se eliminan las columnas legacy si las columnas de destino ya existen,
-- evitando romper esquemas que aún no hayan aplicado la migración 005.

DO $$
BEGIN
    -- asiento_contable.hash_anterior (legacy) → hash_previo (vigente)
    IF EXISTS (
        SELECT 1 FROM information_schema.columns
        WHERE table_schema = current_schema()
          AND table_name = 'asiento_contable'
          AND column_name = 'hash_previo'
    ) AND EXISTS (
        SELECT 1 FROM information_schema.columns
        WHERE table_schema = current_schema()
          AND table_name = 'asiento_contable'
          AND column_name = 'hash_anterior'
    ) THEN
        ALTER TABLE asiento_contable DROP COLUMN hash_anterior;
    END IF;

    -- asiento_contable.hash_actual (legacy) → hash (vigente)
    IF EXISTS (
        SELECT 1 FROM information_schema.columns
        WHERE table_schema = current_schema()
          AND table_name = 'asiento_contable'
          AND column_name = 'hash'
    ) AND EXISTS (
        SELECT 1 FROM information_schema.columns
        WHERE table_schema = current_schema()
          AND table_name = 'asiento_contable'
          AND column_name = 'hash_actual'
    ) THEN
        ALTER TABLE asiento_contable DROP COLUMN hash_actual;
    END IF;

    -- linea_asiento.descripcion (legacy) → concepto_linea (vigente)
    IF EXISTS (
        SELECT 1 FROM information_schema.columns
        WHERE table_schema = current_schema()
          AND table_name = 'linea_asiento'
          AND column_name = 'concepto_linea'
    ) AND EXISTS (
        SELECT 1 FROM information_schema.columns
        WHERE table_schema = current_schema()
          AND table_name = 'linea_asiento'
          AND column_name = 'descripcion'
    ) THEN
        ALTER TABLE linea_asiento DROP COLUMN descripcion;
    END IF;
END $$;

COMMENT ON COLUMN asiento_contable.hash_previo IS 'Hash del asiento anterior en la cadena (sustituye a hash_anterior).';
COMMENT ON COLUMN asiento_contable.hash IS 'Hash encadenado del asiento actual (sustituye a hash_actual).';
COMMENT ON COLUMN linea_asiento.concepto_linea IS 'Concepto de la línea de asiento (sustituye a descripcion).';
