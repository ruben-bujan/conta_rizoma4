CREATE TABLE IF NOT EXISTS numeracion_asiento (
    empresa_id VARCHAR(50) PRIMARY KEY,
    ultimo_indice BIGINT NOT NULL CHECK (ultimo_indice >= -1)
);

INSERT INTO numeracion_asiento (empresa_id, ultimo_indice)
SELECT e.empresa_id, GREATEST(
    COALESCE((SELECT MAX(a.indice) FROM asiento_contable a WHERE a.empresa_id = e.empresa_id), -1),
    COALESCE((SELECT MAX(l.indice_reservado) FROM leases l WHERE l.empresa_id = e.empresa_id), -1)
)
FROM (
    SELECT empresa_id FROM asiento_contable
    UNION
    SELECT empresa_id FROM leases
) e
ON CONFLICT (empresa_id) DO UPDATE
SET ultimo_indice = GREATEST(numeracion_asiento.ultimo_indice, EXCLUDED.ultimo_indice);

CREATE OR REPLACE FUNCTION conta_guarda_numeracion_asiento()
RETURNS TRIGGER AS $$
BEGIN
    IF TG_OP = 'UPDATE' AND NEW.ultimo_indice < OLD.ultimo_indice THEN
        RAISE EXCEPTION 'La numeración de asientos no puede retroceder'
            USING ERRCODE = '23514';
    END IF;
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

DROP TRIGGER IF EXISTS trg_numeracion_asiento ON numeracion_asiento;
CREATE TRIGGER trg_numeracion_asiento
    BEFORE UPDATE ON numeracion_asiento
    FOR EACH ROW EXECUTE FUNCTION conta_guarda_numeracion_asiento();
