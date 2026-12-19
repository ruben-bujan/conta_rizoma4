# Acta de aceptación final — producción

Estado: **FIRMADA**. Autoriza la puesta en marcha de la Suite Rizoma en entorno piloto de red interna para CORPORACIÓN FAMILIAR BUJÁN GONZÁLEZ (CFBG).

Fecha de firma: 2026-12-19.

## Objeto

Declarar el cumplimiento del plan de producción de la Suite Rizoma y de las puertas P0–P8 en el alcance que esta acta identifica. Es la puerta final P8 (`PLAN_CIERRE_BRECHAS.md`).

## Alcance que cubre

- Puesta en marcha del stack completo en este servidor: 18 servicios `healthy` más el worker `worker-rizomizador` activo (perfil `rizomizador`).
- Empresa única activa: `CFBG — CORPORACIÓN FAMILIAR BUJÁN GONZÁLEZ`, moneda EUR, marco `PGC_ES`, país ES, grupo CFBG, participación de matriz 100 %, ejercicio natural 01-01 a 12-31.
- Autenticación activa en `rizoma4` (token JWT de servicio válido) y en `conta-rizoma4` (usuarios `worker@rizoma4.corp` y `admin@cfbg.local`, ambos con empresa CFBG y rol admin; contraseñas solo en `.env`).
- Bases de datos limpias e inicializadas el 2026-12-19:
  - PostgreSQL `conta_rizoma4`: 144 tablas, DDL canónico y migraciones 001–028 aplicadas; 2 usuarios; 0 asientos.
  - PostgreSQL `rizoma4`: 40 tablas; tenant `suite` y usuario de servicio `servicio@suite.local` con rol admin; 0 casos.
  - PostgreSQL `soporte_probatorio`: 5 tablas del esquema inicial.
  - MariaDB `Contabilidad` (JV_VECTOR): base recreada; tablas creadas por la aplicación.
  - Volumen `portal_data`: base y archivos de interesados limpiados.
- Copia de seguridad previa a la limpieza: `backups/20261219_073628` (PostgreSQL, MariaDB, volúmenes y configuración).
- Scripts de backup y restauración actualizados para incluir `soporte_probatorio`, `soporte_data` y `analisis_data`; copia verificada en `backups/20261219_074803`.
- Nginx escuchando solo en HTTPS (puerto 443) con el certificado autofirmado existente, válido hasta 2027-12-02. El puerto 80 lo ocupa otro servicio y no se ha tocado.
- Entrada de cron rota (`system/scripts/mariadb_backup.sh`) eliminada. El backup de la suite queda manual por decisión del responsable.
- Alertmanager en local; sin canal externo configurado.
- PGC-PYMES no activado; se usa `PGC_ES` como marco contable.

## Evidencias verificadas en esta sesión (2026-12-19)

- `rizoma4` `GET /auth/me` con `RIZOMA4_TOKEN`: HTTP 200; usuario de servicio con permisos `*`.
- `conta-rizoma4` login de `worker@rizoma4.corp` y `admin@cfbg.local`: HTTP 200, empresa `CFBG`.
- `conta-rizoma4` `GET /empresas`: devuelve únicamente CFBG con los datos configurados.
- `conta-rizoma4` `GET /asientos`: HTTP 200, lista vacía.
- `conta-rizoma4` `GET /auth/me` para ambos usuarios: HTTP 200, empresa `CFBG`, rol `admin`.
- Worker `worker-rizomizador`: prueba `--una-vez` correcta, 0 asientos pendientes.
- Nginx `GET https://localhost/health`: HTTP 200, `{"status":"ok","tls":"terminated"}`.
- Servicios del stack en estado `healthy`; sin errores recientes en logs de `rizoma4`, `conta-rizoma4`, `soporte-probatorio`, `jv-vector` y `portal`.
- Errores encontrados y corregidos durante la puesta en marcha: `docker-compose.yml` usaba la etiqueta inexistente `prom/mysqld-exporter:v0.15.3` (corregida a `v0.15.1`); `conta-rizoma4` no montaba `config/empresas.yaml` de producción (añadido volumen); el worker `worker-rizomizador` heredaba un healthcheck HTTP que no aplica a un proceso sin servidor web (desactivado); `RIZOMA4_TOKEN` inicial no era un JWT válido y la contraseña del worker no coincidía con la base (corregidos y verificados).
- TSA de terceros: comprobado que el endpoint gratuito de ACCV (Generalitat Valenciana, `http://tss.accv.es:8318/tsa`) responde HTTP 200 a una solicitud RFC 3161. No se ha integrado todavía en `attestia`.
- Última suite completa de pruebas: RC=0 el 2026-12-18 (`suite_pruebas/db/resultados_pruebas_20261218_182458.txt`). No se ha reejecutado la suite completa después de la limpieza de bases del 2026-12-19.

## Evidencia histórica de las puertas P0–P8

- Suite segura e `integration` sobre PostgreSQL aislado con PGC sintéticos; delegación, revocación y visado verificados.
- Decisiones doctrinales A3, C3, C4, D3, E1, G2, G4, F2, F3, D4, B1 y B2 confirmadas y documentadas en `acta_activacion.md`.
- Smoke HTTP con roles reales: sin delegación 403, con delegación vigente 201, tras revocación 403.
- Restauración ensayada y verificación dual documentadas; restauración completa ejecutada con código 0 antes de esta acta.

## Alcance que no cubre

- Aprobar los borradores INCIVSA ni publicar datos contables de INCIVSA como aprobados.
- Sustituir la revisión contable humana ni los documentos fuente exigidos para cada asiento.
- Considerar cualificada eIDAS la firma actual de `attestia`: usa RSA-PSS con SHA-256 sin TSA integrado ni QSCD; el sello ACCV está verificado como disponible, pero su integración queda pendiente.
- Acreditar un certificado TLS de CA pública: el certificado actual es autofirmado para red interna.
- Automatizar el backup o el canal externo de alertas: ambos quedan manuales/locales por decisión del responsable.
- Activar PGC-PYMES: expresamente no activado para la piloto.

## Invariantes bloqueantes confirmados

1. No borrar ni reescribir asientos, líneas ni eventos; las correcciones son append-only.
2. Todo asiento cuadra en debe/haber y la cadena hash es válida.
3. Toda mutación tiene actor autenticado, rol, empresa y autorización vigente.
4. Existe aislamiento por empresa.
5. Las fechas económica, de conocimiento y de registro están separadas; no se falsifica el pasado.
6. INCIVSA no se publica como aprobado sin acta firmada.
7. No aparecen secretos, NIF, CIF, nombres propios ni hashes en logs o respuestas.
8. La documentación fuente exigida está vinculada al asiento correspondiente.
9. La copia previa existe y la restauración fue ensayada.

Cualquier violación de estos invariantes bloquea. Toda desviación doctrinal distinta se registra como alarma con responsable y fecha, sin bloquear por sí sola.

## Reservas

- La revisión independiente la ejerce el mismo responsable en esta piloto; no hay separación de funciones efectiva.
- El backup no está automatizado y no hay alerta externa; el RPO/RTO dependen de la operación manual.
- El marco PGC cargado procede del conjunto canónico/sintético del repositorio; la carga del PGC real de la empresa queda pendiente si se requiere.
- La firma de `attestia` es avanzada, no cualificada; no hay TSA ni QSCD integrados todavía.

## Firmantes

En la fecha 2026-12-19, firma electrónicamente mediante este acta:

- `DIRECTOR (responsable del proyecto)`: **Rubén Buján Blasco** — firmado el 2026-12-19.
- `ADMIN de operación`: **Rubén Buján Blasco** — firmado el 2026-12-19.
- `Revisor independiente`: **Rubén Buján Blasco** — firmado el 2026-12-19.

Reserva expresa: en esta piloto los tres roles recaen en la misma persona; para producción con separación de funciones se requiere designar un revisor independiente distinto.
