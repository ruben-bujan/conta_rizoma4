# Proveedores QSCD / TSA gratuitos — investigación para attestia

Fecha: 2026-12-06
Objeto: opciones gratuitas o de bajo costo para dotar a attestia de sello de tiempo cualificado (TSA) y dispositivo de creación de firma cualificado (QSCD), necesarios para que las firmas de attestia tengan valor legal pleno bajo eIDAS.

## Conclusión ejecutiva

No existe un endpoint público, gratuito y **cualificado eIDAS** de TSA. Todos los servicios gratuitos son RFC 3161 básicos: técnicamente válidos pero sin presunción legal de exactitud (art. 41.2 eIDAS). Los sellos cualificados se venden (o se prueban con cupos muy limitados). Para QSCD (hardware de firma cualificado) no hay alternativa gratuita: requiere hardware criptográfico certificado o un proveedor de servicios de confianza cualificado (QTSP).

## TSA gratuito (RFC 3161 básico — sin presunción legal eIDAS)

| Proveedor | URL | Cualificado eIDAS | Notas |
|-----------|-----|-------------------|-------|
| FreeTSA | https://freetsa.org/tsr | No | Comunitario, sin SLA, sin entidad jurídica identificada. sha256 soportado. |
| Open TSA | https://tsr.open-tsa.eu | No | Código abierto, operado en Europa, sin cuenta, sin rate limit para uso normal. CA propia no en trust stores públicas. |
| Certum (TSA básica) | http://time.certum.pl | No | Gratuita para uso privado/sin ánimo de lucro. Empresa polaca con QTSP, pero el endpoint gratuito no es cualificado. |
| DigiCert (code signing) | https://timestamp.digicert.com | No | Gratuita para firma de código; no cualificada eIDAS. |
| Sectigo | https://timestamp.sectigo.com | No | Gratuita; no cualificada. |

### Ejemplo de uso (FreeTSA / Open TSA)

```bash
# Crear solicitud de sello de tiempo sobre el hash de un fichero
openssl ts -query -data documento.pdf -no_nonce -sha256 -out documento.tsq

# Enviar al TSA y obtener el sello
curl -H "Content-Type: application/timestamp-query" \
     --data-binary '@documento.tsq' \
     https://freetsa.org/tsr > documento.tsr

# Verificar el sello
openssl ts -verify -in documento.tsr -queryfile documento.tsq -CAfile cacert.pem
```

## TSA cualificado eIDAS — opciones gratuitas limitadas o de prueba

| Proveedor | URL | Tipo | Condición gratuita |
|-----------|-----|------|-------------------|
| qtsa.eu | https://qtsa.eu/free-timestamps/ | Cualificado eIDAS | 50 timestamps cualificados gratis para test (formulario, evaluación de software). |
| Sectigo (España) | https://timestamp.sectigo.com/qualified | Cualificado | FUP: ≥15 s entre peticiones. Certificado válido hasta 3.8.2034. |
| Cartão de Cidadão (Portugal) | http://ts.cartaodecidadao.pt/tsa/server | Cualificado | Sin autenticación. Válido hasta 30.10.2032. |
| APED (Grecia) | https://timestamp.aped.gov.gr/qtss | Cualificado | Válido hasta 23.11.2030. |
| Izenpe (España) | http://tsa.izenpe.com | Cualificado | Válido hasta 6.3.2029. |
| ACCV (España) | http://tss.accv.es:8318/tsa | Cualificado | Válido hasta 25.2.2029. |
| belgium.be (Bélgica) | http://tsa.belgium.be/connect | Cualificado | Válido hasta 9.12.2028. |
| Ministerio Defensa (Italia) | http://tsapkiff.difesa.it/tsa | Cualificado | Válido hasta 18.10.2036. |

**Nota:** estos endpoints cualificados son gratuitos pero con FUP (límite de uso justo) y sin SLA comercial. Para producción con valor legal pleno se recomienda contratar un QTSP (Evidency, D-Trust, Certum cualificado, SK ID, Utimaco, GlobalSign, DigiCert cualificado) con precios desde ~500 €/mes.

## QSCD (dispositivo de creación de firma cualificado)

No hay proveedor gratuito de QSCD. Requiere hardware criptográfico certificado (token, HSM o tarjeta criptográfica) emitido por un QTSP. Opciones:

- **Token criptográfico cualificado** (eIDAS): compra de hardware + certificado cualificado. Proveedores: FNMT-RCM (España), Izenpe, ACCV, Certum, D-Trust, etc.
- **HSM cualificado** en la nube: HSM como servicio de proveedores cualificados (Utimaco, Thales, etc.), de pago.
- **Firma remota cualificada (RQS)**: servicio de un QTSP que custodia la clave cualificada y firma por petición autorizada. De pago, con suscripción.

## Recomendación para attestia

1. **Corto plazo (gratis, valor probatorio básico):** integrar FreeTSA u Open TSA como TSA RFC 3161 básico en `attestia/integracion/tsa.py`. Esto da sello de tiempo criptográfico verificable, aunque sin presunción legal eIDAS.
2. **Medio plazo (valor legal pleno):** contratar un QTSP con TSA cualificado y QSCD/firma remota cualificada. Candidatos gratuitos para empezar a probar: qtsa.eu (50 sellos cualificados gratis) o endpoints cualificados de Sectigo/Izenpe/ACCV/belgium.be con FUP.
3. **Integración:** el endpoint TSA se invoca tras `POST /firmar` para sellar el `firma_hex` y el timestamp, almacenando el token `.tsr` junto a la firma para auditoría.

## Archivos relacionados

- `attestia/` — API de firma actual (RSA-PSS + SHA-256). Desde el 19/12/2026 integra sello de tiempo RFC 3161 con ACCV (`attestia/integracion/tsa.py`, variable `ATTESTIA_TSA_URL`); sigue sin QSCD y la firma no se declara cualificada.
- `conta-rizoma4/gobernanza/acta_aprobacion_matriz_competencias.md` — matriz de competencias aprobada (para validar quién firma antes de delegar en attestia).
- `PLAN_CIERRE_BRECHAS.md` — carencia A pendiente (comercial).
