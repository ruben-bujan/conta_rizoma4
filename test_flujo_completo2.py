import subprocess, sys, time, os, json

sys.path.insert(0, "/home/ruben/MyProyecto/conta-rizoma4")
sys.path.insert(0, "/home/ruben/MyProyecto/rizoma4")

# Iniciar servidor con variables de entorno correctas
env = os.environ.copy()
env.update({
    'CONTA_PG_HOST': '/run/postgresql',
    'CONTA_PG_PORT': '5432',
    'CONTA_PG_DB': 'conta_rizoma4',
    'CONTA_PG_USER': 'ruben',
    'CONTA_PG_PASSWORD': 'x',
})

print("Iniciando servidor...")
proc = subprocess.Popen([sys.executable, '-m', 'uvicorn', 'conta_rizoma4.api.main:app', '--host', '0.0.0.0', '--port', '8000'], env=env, cwd='/home/ruben/MyProyecto/conta-rizoma4')
time.sleep(3)

import urllib.request
import urllib.error

def http_request(method, url, data=None, token=None):
    headers = {'Content-Type': 'application/json'}
    if token:
        headers['Authorization'] = f'Bearer {token}'
    if data:
        data = json.dumps(data).encode()
    req = urllib.request.Request(url, data=data, headers=headers, method=method)
    try:
        resp = urllib.request.urlopen(req)
        return resp.status, json.loads(resp.read())
    except urllib.error.HTTPError as e:
        try:
            return e.code, json.loads(e.read())
        except:
            return e.code, str(e.read())

# Verificar servidor
print("Probando servidor...")
try:
    resp = urllib.request.urlopen('http://localhost:8000/health')
    print(f"Servidor: {resp.read().decode()}")
except Exception as e:
    print(f"Error conectando: {e}")
    proc.terminate()
    sys.exit(1)

# Login
print("\nHaciendo login...")
data = json.dumps({'email': 'rubenbujanblasco@protonmail.com', 'password': 'Ai_suite_pruebas'}).encode()
req = urllib.request.Request('http://localhost:8000/auth/login', data=data, headers={'Content-Type': 'application/json'})
try:
    resp = urllib.request.urlopen(req)
    token_data = json.loads(resp.read())
    token = token_data['access_token']
    print(f"Token obtenido: {token[:40]}...")
except Exception as e:
    print(f"Error login: {e}")
    proc.terminate()
    sys.exit(1)

# Crear operación
print("\nCreando operación...")
data = json.dumps({
    'operacion_id': 'OP-TEST-001',
    'nombre': 'Prueba de persistencia',
    'tipo_operacion': 'servicio',
    'subdominio_iae_codigo': '0',
    'importe_base_centimos': 100000,
    'tipo_iva_centimos': 21000,
    'fecha': '2025-12-14'
}).encode()
req = urllib.request.Request('http://localhost:8000/api-externo/operaciones', data=data, headers={
    'Content-Type': 'application/json',
    'Authorization': f'Bearer {token}'
})
try:
    resp = urllib.request.urlopen(req)
    print(f"Operación creada: {resp.read().decode()}")
except urllib.error.HTTPError as e:
    print(f"Error creando operación: {e.code} - {e.read().decode()}")

# Listar operaciones
print("\nListando operaciones...")
req = urllib.request.Request('http://localhost:8000/api-externo/operaciones', headers={
    'Authorization': f'Bearer {token}'
})
try:
    resp = urllib.request.urlopen(req)
    print(f"Operaciones: {resp.read().decode()}")
except urllib.error.HTTPError as e:
    print(f"Error listando operaciones: {e.code} - {e.read().decode()}")

# Ver estado de la operación creada
print("\nVerificando estado de OP-EXT-001...")
req = urllib.request.Request('http://localhost:8000/api-externo/estado/OP-EXT-001', headers={
    'Authorization': f'Bearer {token}'
})
try:
    resp = urllib.request.urlopen(req)
    print(f"Estado: {resp.read().decode()}")
except urllib.error.HTTPError as e:
    print(f"Error obteniendo estado: {e.code} - {e.read().decode()}")

# Ver asiento de la operación creada
print("\nVerificando asiento de OP-EXT-001...")
req = urllib.request.Request('http://localhost:8000/api-externo/asientos/OP-EXT-001', headers={
    'Authorization': f'Bearer {token}'
})
try:
    resp = urllib.request.urlopen(req)
    print(f"Asiento: {resp.read().decode()}")
except urllib.error.HTTPError as e:
    print(f"Error obteniendo asiento: {e.code} - {e.read().decode()}")

proc.terminate()
print("\n=== Prueba completa completada ===")
