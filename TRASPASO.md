# TRASPASO — Estado actual del ecosistema

Fecha: 2026-11-29

## Proyectos

### rizoma4 (~/MyProyecto/rizoma4)
- Versión: 0.4.0 (v3.7.49+)
- Estado: entregable. Suite 5179 passed. Docker OK.
- BD: PostgreSQL `rizoma4` (vacía en prod; SQLite por caso en data/casos/).
- Commit: 66ca239 (lazy parsers)

### conta-rizoma4 (~/MyProyecto/conta-rizoma4)
- Versión: 0.1.0
- Estado: entregable. Suite 371 passed. Wheel generado.
- Integración attestia: visado llama a attestia (firma_hex).
- documento_ref expuesto en AsientoOut.
- Commit: 30ac0bc

### soporte-probatorio (~/MyProyecto/soporte-probatorio)
- Versión: 0.1.0
- Estado: entregable. Suite 1054 passed. Wheel generado.
- Integración rizoma4: adaptador HTTP (2 tests passed).
- Commit: 796e961

### attestia (~/MyProyecto/attestia)
- Versión: 0.1.0
- Estado: operativo. Firma avanzada (RSA-PSS), API REST, persistencia hash chain.
- Wheel generado.

## Pipeline E2E
soporte-probatorio → rizoma4 → conta-rizoma4: verificada (caso CASO-A269F573 persistido en rizoma4, asientos en conta).

## Pendientes
- Firma cualificada (QSCD) en attestia
- Gobernanza horizontal (extraer de rizoma4)
- Verificación E2E completa con los tres servicios levantados
