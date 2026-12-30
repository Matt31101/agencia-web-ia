"""Prueba local de los datos extra, auditoría web y competencia (sin internet).

Ejecutar desde la raíz:
    .\\.venv\\Scripts\\python.exe pruebas\\prueba-datos-extra-local.py
"""

from __future__ import annotations

import sys
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from unittest.mock import patch

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ / "backend"))

from app.models.negocio import Negocio  # noqa: E402
from app.services import zona  # noqa: E402
from app.services.auditoria_local import auditar_web_negocio  # noqa: E402
from app.services.buscador import convertir_elemento  # noqa: E402
from app.services.exportacion_excel import COLUMNAS  # noqa: E402
from app.services.zona import analizar_zona_negocio  # noqa: E402

fallos = 0
total = 0


def comprobar(descripcion: str, condicion: bool, detalle: str = "") -> None:
    global fallos, total
    total += 1
    if condicion:
        print(f"  [ OK  ] {descripcion}")
    else:
        fallos += 1
        print(f"  [FALLO] {descripcion} {detalle}")


# --- 1. Mapeo de etiquetas OSM a campos nuevos ---
elemento_osm = {
    "type": "node",
    "id": 12345,
    "lat": -34.905,
    "lon": -56.155,
    "tags": {
        "name": "Bar Prueba",
        "amenity": "restaurant",
        "cuisine": "pizza;parrilla",
        "payment:credit_cards": "yes",
        "payment:cash": "yes",
        "payment:debit_cards": "no",
        "wheelchair": "yes",
        "toilets:wheelchair": "yes",
        "takeaway": "yes",
        "delivery": "yes",
        "outdoor_seating": "no",
        "contact:instagram": "@barprueba",
        "contact:facebook": "https://facebook.com/barprueba",
        "contact:tiktok": "@barprueba",
        "contact:whatsapp": "+598 99 123 456",
        "opening_hours": "Mo-Fr 09:00-18:00",
        "website": "https://barprueba.test",
    },
}
registro = convertir_elemento(elemento_osm, "Restaurante", "Montevideo", "Centro")
comprobar("OSM completa tipo de cocina", registro["tipo_cocina"] == "pizza;parrilla")
comprobar(
    "OSM arma medios de pago",
    "Tarjetas de crédito" in registro["medios_pago"]
    and "Efectivo" in registro["medios_pago"]
    and "débito" not in registro["medios_pago"].lower(),
    registro["medios_pago"],
)
comprobar(
    "OSM arma accesibilidad",
    "Accesible en silla de ruedas" in registro["accesibilidad"]
    and "Baño accesible" in registro["accesibilidad"],
    registro["accesibilidad"],
)
comprobar(
    "OSM arma servicios",
    "Para llevar" in registro["servicios"] and "Delivery" in registro["servicios"],
    registro["servicios"],
)
comprobar(
    "OSM normaliza Instagram",
    registro["instagram"] == "https://instagram.com/barprueba",
    registro["instagram"],
)
comprobar(
    "OSM conserva Facebook",
    registro["facebook"] == "https://facebook.com/barprueba",
    registro["facebook"],
)
comprobar(
    "OSM guarda otras redes",
    "https://tiktok.com/barprueba" in registro["redes_extra"],
    registro["redes_extra"],
)
comprobar(
    "OSM guarda WhatsApp web",
    "+598 99 123 456" in registro["whatsapp_web"],
    registro["whatsapp_web"],
)


# --- 2. Auditoría web contra un servidor local de prueba ---
HTML_PRUEBA = """<!doctype html>
<html lang="es">
<head>
  <title>Bar Prueba | Comida casera</title>
  <meta name="description" content="Bar de pruebas en Montevideo.">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <meta name="generator" content="WordPress 6.4">
</head>
<body>
  <h1>Bar Prueba</h1>
  <p>Comida casera y pizzas al horno de leña.</p>
  <a href="https://www.instagram.com/barprueba">Instagram</a>
  <a href="https://facebook.com/barprueba">Facebook</a>
  <a href="https://wa.me/59899123456">WhatsApp</a>
  <a href="mailto:hola@barprueba.test">Escribinos</a>
  <a href="tel:+598 99 123 456">Llamar</a>
  <a href="/reservas">Reservar mesa</a>
  <form action="/contacto"><input name="email"></form>
  <p>© 2020 Bar Prueba. Todos los derechos reservados.</p>
</body>
</html>"""


class ManejadorPrueba(BaseHTTPRequestHandler):
    def do_GET(self) -> None:  # noqa: N802
        if self.path.startswith("/roto"):
            self.send_response(404)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.end_headers()
            self.wfile.write(b"<html><body>No existe</body></html>")
            return
        cuerpo = HTML_PRUEBA.encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(cuerpo)))
        self.end_headers()
        self.wfile.write(cuerpo)

    def log_message(self, formato: str, *args) -> None:
        pass


servidor = ThreadingHTTPServer(("127.0.0.1", 0), ManejadorPrueba)
puerto = servidor.server_address[1]
hilo = threading.Thread(target=servidor.serve_forever, daemon=True)
hilo.start()

try:
    negocio = Negocio(
        nombre="Bar Prueba",
        categoria="Restaurante",
        sitio_web=f"http://127.0.0.1:{puerto}/",
        telefono="",
        telefono_google="",
        correo="",
        correo_google="",
        sitio_web_google="",
        resumen_google="",
        whatsapp_web="",
        instagram="",
        facebook="",
        redes_extra="",
    )
    resultado = auditar_web_negocio(negocio)
    comprobar("Auditoría web termina en ok", negocio.web_estado == "ok", resultado)
    comprobar(
        "Auditoría detecta título y descripción",
        resultado["titulo"] == "Bar Prueba | Comida casera"
        and resultado["descripcion"] == "Bar de pruebas en Montevideo.",
        f"{resultado.get('titulo')} / {resultado.get('descripcion')}",
    )
    comprobar("Auditoría detecta Viewport (celulares)", resultado["responsive"] is True)
    comprobar("Auditoría detecta formulario", resultado["formularios"] == 1)
    comprobar("Auditoría detecta año de copyright", resultado["ultimo_ano"] == 2020)
    comprobar(
        "Auditoría detecta plataforma",
        "WordPress" in resultado["plataforma"],
        resultado["plataforma"],
    )
    comprobar(
        "Auditoría extrae correo si faltaba",
        negocio.correo_google == "hola@barprueba.test",
        negocio.correo_google,
    )
    comprobar(
        "Auditoría extrae teléfono si faltaba",
        "598" in negocio.telefono_google,
        negocio.telefono_google,
    )
    comprobar(
        "Auditoría extrae WhatsApp si faltaba",
        negocio.whatsapp_web == "59899123456",
        negocio.whatsapp_web,
    )
    comprobar(
        "Auditoría completa Instagram y Facebook",
        negocio.instagram.endswith("instagram.com/barprueba")
        and negocio.facebook.endswith("facebook.com/barprueba"),
        f"{negocio.instagram} / {negocio.facebook}",
    )
    comprobar(
        "Auditoría detecta enlace de reservas",
        any(enlace["tipo"] == "Reservas" for enlace in resultado["enlaces"]),
        resultado["enlaces"],
    )
    comprobar(
        "Auditoría descuenta por copyright viejo",
        any("desactualizado" in obs for obs in resultado["observaciones"]),
        resultado["observaciones"],
    )

    negocio_roto = Negocio(
        nombre="Web Rota",
        sitio_web=f"http://127.0.0.1:{puerto}/roto",
    )
    roto = auditar_web_negocio(negocio_roto)
    comprobar(
        "Web con error 404 se guarda como error",
        negocio_roto.web_estado == "error" and roto.get("estado_http") == 404,
        roto,
    )

    negocio_sin_web = Negocio(nombre="Sin Web", sitio_web="", sitio_web_google="")
    sin_web = auditar_web_negocio(negocio_sin_web)
    comprobar(
        "Negocio sin web se marca como sin_web",
        negocio_sin_web.web_estado == "sin_web" and sin_web["estado"] == "sin_web",
        sin_web,
    )
finally:
    servidor.shutdown()
    servidor.server_close()


# --- 3. Competencia cercana con Overpass simulado ---
class RespuestaFalsa:
    status_code = 200

    def json(self) -> dict:
        return {
            "elements": [
                {
                    "type": "node",
                    "id": 1,
                    "lat": -34.905,
                    "lon": -56.155,
                    "tags": {"name": "Mi Restaurante", "amenity": "restaurant"},
                },
                {
                    "type": "node",
                    "id": 2,
                    "lat": -34.9041,
                    "lon": -56.155,
                    "tags": {"name": "Competidor Cerca", "amenity": "restaurant"},
                },
                {
                    "type": "node",
                    "id": 3,
                    "lat": -34.9010,
                    "lon": -56.155,
                    "tags": {"name": "Competidor Medio", "amenity": "restaurant"},
                },
                {
                    "type": "node",
                    "id": 4,
                    "lat": -34.8975,
                    "lon": -56.155,
                    "tags": {"name": "Competidor Lejos", "amenity": "restaurant"},
                },
            ]
        }


negocio_zona = Negocio(
    nombre="Mi Restaurante",
    categoria="Restaurante",
    ciudad="Montevideo",
    barrio="Centro",
    latitud=-34.905,
    longitud=-56.155,
    competencia_json="",
)
with patch.object(zona.httpx, "post", return_value=RespuestaFalsa()) as simulada:
    datos_zona = analizar_zona_negocio(negocio_zona)
    llamada = simulada.call_args
    consulta_enviada = llamada.kwargs["data"]["data"] if llamada else ""
comprobar("Zona excluye el negocio propio", "Mi Restaurante" not in [c["nombre"] for c in datos_zona["cercanos"]])
comprobar("Zona cuenta competidores a 300 m", datos_zona["r300"] == 1, datos_zona)
comprobar("Zona cuenta competidores a 500 m", datos_zona["r500"] == 2, datos_zona)
comprobar("Zona cuenta competidores a 1 km", datos_zona["r1000"] == 3, datos_zona)
comprobar(
    "Zona ordena competidores por distancia",
    [c["nombre"] for c in datos_zona["cercanos"]]
    == ["Competidor Cerca", "Competidor Medio", "Competidor Lejos"],
    datos_zona["cercanos"],
)
comprobar(
    "Zona consulta Overpass con la categoría correcta",
    'nwr["amenity"="restaurant"](around:1000,-34.905,-56.155)' in consulta_enviada,
    consulta_enviada,
)
comprobar(
    "Zona guarda distancia al centro de Montevideo",
    isinstance(datos_zona["distancia_centro_m"], int)
    and datos_zona["centro_referencia"] == "Montevideo",
    datos_zona,
)
comprobar(
    "Zona persiste el resultado en el negocio",
    '"r1000": 3' in negocio_zona.competencia_json,
    negocio_zona.competencia_json,
)

negocio_lejos = Negocio(
    nombre="Sin Coordenadas",
    categoria="Restaurante",
    latitud=None,
    longitud=None,
    latitud_google=None,
    longitud_google=None,
)
try:
    analizar_zona_negocio(negocio_lejos)
    comprobar("Zona sin coordenadas da error claro", False)
except zona.ErrorZona as error:
    comprobar(
        "Zona sin coordenadas da error claro",
        "coordenadas" in error.mensaje.lower(),
        error.mensaje,
    )


# --- 4. Excel ampliado ---
titulos = [columna.titulo for columna in COLUMNAS]
for titulo in (
    "Instagram",
    "Facebook",
    "WhatsApp web",
    "Tipo de cocina",
    "Medios de pago",
    "Accesibilidad",
    "Servicios",
    "Etiquetas",
    "Estado web",
    "Puntaje web",
    "Competidores 300 m",
    "Competidores 500 m",
    "Competidores 1 km",
    "Distancia al centro (m)",
):
    comprobar(f"Excel incluye columna «{titulo}»", titulo in titulos)

print("")
print(f"Resultado: {total - fallos}/{total} pruebas OK")
sys.exit(0 if fallos == 0 else 1)
