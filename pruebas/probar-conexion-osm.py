"""Comprueba qué servidor de Overpass responde mejor desde tu conexión."""

import time

import httpx

CABECERAS = {"User-Agent": "AgenciaWebIA/0.1 (prueba local)"}

CONSULTA = """
[out:json][timeout:25];
node["shop"="bakery"](around:800,-34.5803,-58.4245);
out center 5;
"""

SERVIDORES = [
    "https://overpass-api.de/api/interpreter",
    "https://overpass.kumi.systems/api/interpreter",
    "https://overpass.private.coffee/api/interpreter",
    "https://maps.mail.ru/osm/tools/overpass/api/interpreter",
]

for servidor in SERVIDORES:
    inicio = time.time()
    try:
        respuesta = httpx.post(
            servidor,
            data={"data": CONSULTA},
            headers=CABECERAS,
            timeout=45,
        )
        segundos = round(time.time() - inicio, 1)
        elementos = respuesta.json().get("elements", [])
        print(f"OK   {segundos:>5}s  HTTP {respuesta.status_code}  {len(elementos)} resultados  {servidor}")
    except Exception as error:  # noqa: BLE001
        segundos = round(time.time() - inicio, 1)
        print(f"FALLO {segundos:>4}s  {type(error).__name__:<14} {servidor}")
