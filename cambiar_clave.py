from conta_rizoma4.auth import hash_password
from conta_rizoma4.config.postgresql import PG_URL
import psycopg

nueva_clave = 'Ai_suite_pruebas'
hash_ = hash_password(nueva_clave)

conn = psycopg.connect(PG_URL)
with conn.cursor() as cur:
    cur.execute(
        "UPDATE usuarios SET password_hash = %s, activo = true WHERE email = %s",
        (hash_, 'rubenbujanblasco@protonmail.com')
    )
conn.commit()
conn.close()
print('Contraseña cambiada correctamente')
