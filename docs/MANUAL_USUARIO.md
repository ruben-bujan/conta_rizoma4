# Manual de usuario — conta-rizoma4

## Acceso
- API: http://localhost:8004 (configurable CONTA_API_URL; puerto reasignado desde 8001 para evitar conflicto con rizoma4/JV-VECTOR)
- CLI: `conta` (tras `pip install -e .`)
- Autenticación: Bearer JWT con `CONTA_JWT_SECRET`; obtener token con `POST /auth/login` (email/password).

## Flujo de asiento (Fase 4)
1. Admin reserva lease para operario → POST /leases
2. Operario crea asiento → POST /asientos → BORRADOR
3. Jefe de obra visa → POST /asientos/{id}/visar → VISADO
4. Jefe de producción aprueba → POST /asientos/{id}/aprobar → APROBADO
5. Admin registra resultado de rizomización → POST /asientos/{id}/rizomizar → RIZOMIZADO o EN_CUARENTENA

## Configuración de usuario
Variables: CONTA_API_URL, CONTA_HTTP_URL, CONTA_DEMO_OK, CONTA_SINTETICO_OK.

## API de configuración
GET /config, POST /config/visa/admin, POST /config/visa/user

---

## Sincronización bidireccional con rizoma4 (Extensión)

conta-rizoma4 se sincroniza automáticamente con rizoma4 mediante el **patrón Outbox** y **RabbitMQ** como bus de mensajes.

### Endpoints de sincronización

| Método | Endpoint | Descripción |
|--------|----------|-------------|
| POST | `/api-externo/operaciones` | Crear operación y asiento (se sincroniza con rizoma4) |
| POST | `/api-externo/certificados` | Crear certificado y asiento (se sincroniza con rizoma4) |
| GET | `/api-externo/operaciones/{id}` | Consultar operación |
| GET | `/api-externo/asientos/{id}` | Consultar asiento |
| POST | `/api-externo/validar-cuadrado` | Validar cuadrado (debe = haber) antes de generar |
| POST | `/api-externo/modelo-303/xml` | Generar modelo 303 XML AEAT |
| GET | `/api-externo/estado/{id}` | Estado epistemológico de operación |
| GET | `/api-externo/docs-sincronizacion` | Documentación completa de integración |

### Colas RabbitMQ

| Cola | Dirección | Propósito |
|------|-----------|-----------|
| `rizoma4.asientos` | cuenta → rizoma4 | Asientos creados en cuenta se envían a rizoma4 |
| `cuenta.asientos` | rizoma4 → cuenta | Asientos creados en rizoma4 se envían a cuenta |
| `rizoma4.asientos.dlq` | DLQ | Mensajes fallidos de cola rizoma4.asientos |
| `cuenta.asientos.dlq` | DLQ | Mensajes fallidos de cola cuenta.asientos |

### Flujo de sincronización

1. **Cuenta → Rizoma4:**
   - Usuario crea asiento vía `POST /api-externo/operaciones` o `/api-externo/certificados`
   - El asiento se guarda en PostgreSQL + outbox en **misma transacción**
   - Worker publicador lee el outbox y publica a RabbitMQ (cola `rizoma4.asientos`)
   - Consumidor de rizoma4 lee de RabbitMQ y persiste en SQLite

2. **Rizoma4 → Cuenta:**
   - Rizoma4 crea asiento en SQLite + outbox en misma transacción
   - Worker inverso lee el outbox y publica a RabbitMQ (cola `cuenta.asientos`)
   - Consumidor de cuenta lee de RabbitMQ y persiste en PostgreSQL

### Ejemplo de uso

```bash
# Crear operación (se sincroniza automáticamente con rizoma4)
curl -X POST http://localhost:8004/api-externo/operaciones \
  -H "Authorization: Bearer TU_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "operacion_id": "OP-2025-001",
    "nombre": "Venta de servicios",
    "tipo_operacion": "venta",
    "subdominio_iae_codigo": "6",
    "importe_base_centimos": 100000,
    "tipo_iva_centimos": 21000,
    "fecha": "2025-12-16",
    "lineas": [
      {"cuenta": "430", "debe_centimos": 121000, "haber_centimos": 0},
      {"cuenta": "705", "debe_centimos": 0, "haber_centimos": 100000},
      {"cuenta": "477", "debe_centimos": 0, "haber_centimos": 21000}
    ]
  }'

# Validar cuadrado antes de generar
curl -X POST http://localhost:8004/api-externo/validar-cuadrado \
  -H "Authorization: Bearer TU_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"asientos": [{"cuenta": "430", "tipo_arista": "DEBE", "monto": "1210.00"}, {"cuenta": "705", "tipo_arista": "HABER", "monto": "1000.00"}, {"cuenta": "477", "tipo_arista": "HABER", "monto": "210.00"}]}'
```

**Nota:** Todos los asientos generados se sincronizan automáticamente con rizoma4. No es necesaria intervención manual para la sincronización.

