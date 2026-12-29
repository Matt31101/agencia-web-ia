"""Prueba local de TomTom + Geoapify (sin internet ni claves).

Ejecutar desde la raíz:
    .\\.venv\\Scripts\\python.exe pruebas\\prueba-datos-gratis-local.py
"""

import sys
from pathlib import Path
from unittest.mock import patch

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ / "backend"))

from app.config import settings  # noqa: E402
from app.models.negocio import Negocio  # noqa: E402
from app.services import datos_gratis  # noqa: E402
from app.services.datos_gratis import (  # noqa: E402
    ErrorDatosGratis,
    actualizar_datos_gratis,
    aplicar_datos_externos,
    mapear_geoapify,
    mapear_tomtom,
)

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


resultado_tomtom = {
    "id": "tt-1",
    "type": "poi",
    "title": "Café TomTom",
    "position": {"type": "Point", "coordinates": [-56.16, -34.91]},
    "address": {
        "street": "Av. Brasil",
        "houseNumber": "1234",
        "municipality": "Montevideo",
        "municipalitySubdivision": "Pocitos",
        "countrySubdivision": "Montevideo",
        "country": "Uruguay",
        "countryCodeIso2": "UY",
    },
    "contacts": [
        {
            "type": "default",
            "phones": ["+598 99 111 222"],
            "websites": ["https://cafetomtom.test"],
        }
    ],
    "openingHours": [
        {"date": "2026-12-29", "timeRanges": [{"start": "09:00", "end": "18:00"}]},
        {"date": "2026-12-30", "timeRanges": []},
    ],
    "poiTypes": [
        {"id": "cafe", "name": "Cafetería", "role": "preferred"},
        {"id": "restaurant", "name": "Restaurante", "role": "alternate"},
    ],
}

datos_tt = mapear_tomtom(resultado_tomtom)
comprobar("TomTom mapea teléfono", datos_tt["telefono"] == "+598 99 111 222")
comprobar("TomTom mapea sitio web", datos_tt["sitio_web"] == "https://cafetomtom.test")
comprobar("TomTom arma la dirección", "Av. Brasil 1234" in datos_tt["direccion"] and "Montevideo" in datos_tt["direccion"])
comprobar("TomTom mapea latitud y longitud", datos_tt["latitud"] == -34.91 and datos_tt["longitud"] == -56.16)
comprobar("TomTom elige la categoría preferida", datos_tt["categoria"] == "Cafetería")
comprobar("TomTom arma los tipos", "Cafetería" in datos_tt["tipos"] and "Restaurante" in datos_tt["tipos"])
comprobar("TomTom formatea horarios", "mié 2026-12-30: cerrado" in datos_tt["horarios"] and "mar 2026-12-29: 09:00–18:00" in datos_tt["horarios"], datos_tt["horarios"])

feature_geo = {
    "type": "Feature",
    "geometry": {"type": "Point", "coordinates": [-56.17, -34.92]},
    "properties": {
        "feature_type": "details",
        "name": "Café Geo",
        "formatted": "Bulevar España 999, Montevideo, Uruguay",
        "website": "https://cafegeo.test",
        "opening_hours": "Mo-Fr 10:00-19:00",
        "description": "Café de especialidad.",
        "contact": {"phone": "+598 99 333 444", "email": "hola@cafegeo.test"},
        "categories": ["catering.cafe", "commercial.food_and_drink"],
        "lat": -34.92,
        "lon": -56.17,
    },
}
datos_geo = mapear_geoapify(feature_geo)
comprobar("Geoapify mapea teléfono", datos_geo["telefono"] == "+598 99 333 444")
comprobar("Geoapify mapea correo", datos_geo["email"] == "hola@cafegeo.test")
comprobar("Geoapify mapea sitio web", datos_geo["sitio_web"] == "https://cafegeo.test")
comprobar("Geoapify mapea horarios", datos_geo["horarios"] == "Mo-Fr 10:00-19:00")
comprobar("Geoapify mapea descripción", datos_geo["resumen"] == "Café de especialidad.")
comprobar("Geoapify mapea categorías", "catering.cafe" in datos_geo["tipos"])
comprobar("Geoapify mapea coordenadas", datos_geo["latitud"] == -34.92 and datos_geo["longitud"] == -56.17)

negocio = Negocio(nombre="Café Prueba", direccion="", ciudad="Montevideo", telefono="", clave_unica="prueba")
aplicar_datos_externos(negocio, datos_tt)
comprobar("Aplica TomTom al negocio", negocio.telefono_google == "+598 99 111 222" and negocio.direccion_google.startswith("Av. Brasil"))
comprobar("No pisa el teléfono base", negocio.telefono == "")
comprobar("WhatsApp usa el teléfono externo si el base está vacío", negocio.whatsapp == "59899111222", negocio.whatsapp)

aplicar_datos_externos(negocio, datos_geo, solo_vacios=True, actualizar_email=True)
comprobar("Geoapify completa el correo externo", negocio.correo_google == "hola@cafegeo.test")
comprobar("Geoapify no pisa el teléfono de TomTom", negocio.telefono_google == "+598 99 111 222")
comprobar("Geoapify completa el resumen que faltaba", negocio.resumen_google == "Café de especialidad.")
comprobar("Geoapify no pisa los horarios de TomTom", "2026-12-29" in negocio.horarios_google, negocio.horarios_google)

# Orquestación con proveedores simulados
with patch.object(settings, "tomtom_api_key", ""), patch.object(settings, "geoapify_api_key", ""):
    try:
        actualizar_datos_gratis(Negocio(nombre="X", clave_unica="x"))
        comprobar("Sin claves debe dar error claro", False)
    except ErrorDatosGratis as error:
        comprobar("Sin claves da error 400 con mensaje", error.codigo == 400 and "TOMTOM_API_KEY" in error.mensaje and "GEOAPIFY_API_KEY" in error.mensaje)

with patch.object(settings, "tomtom_api_key", "tt"), patch.object(settings, "geoapify_api_key", "geo"), \
     patch.object(datos_gratis, "_consultar_tomtom", return_value=datos_tt), \
     patch.object(datos_gratis, "_consultar_geoapify", return_value=datos_geo):
    negocio2 = Negocio(nombre="Café Dos", direccion="", ciudad="Montevideo", telefono="", clave_unica="dos")
    proveedores, avisos = actualizar_datos_gratis(negocio2)
    comprobar("Usa TomTom y Geoapify cuando hay dos claves", proveedores == ["TomTom", "Geoapify"])
    comprobar("Marca proveedor combinado", negocio2.proveedor_datos == "tomtom_geoapify")
    comprobar("Guarda correo de Geoapify", negocio2.correo_google == "hola@cafegeo.test")
    comprobar("Guarda fecha de actualización", negocio2.actualizado_google_en is not None)
    comprobar("Sin avisos si todo responde", avisos == [])

with patch.object(settings, "tomtom_api_key", "tt"), patch.object(settings, "geoapify_api_key", "geo"), \
     patch.object(datos_gratis, "_consultar_tomtom", return_value=datos_tt), \
     patch.object(datos_gratis, "_consultar_geoapify", side_effect=ErrorDatosGratis("Geoapify caído", 502)):
    negocio3 = Negocio(nombre="Café Tres", direccion="", ciudad="Montevideo", telefono="", clave_unica="tres")
    proveedores3, avisos3 = actualizar_datos_gratis(negocio3)
    comprobar("Si falla Geoapify igual guarda TomTom", proveedores3 == ["TomTom"])
    comprobar("Deja aviso de Geoapify", len(avisos3) == 1 and "Geoapify caído" in avisos3[0])
    comprobar("Marca proveedor TomTom", negocio3.proveedor_datos == "tomtom")

print()
if fallos == 0:
    print(f"  RESULTADO: {total}/{total} pruebas correctas.")
    sys.exit(0)
print(f"  RESULTADO: {fallos} de {total} pruebas fallaron.")
sys.exit(1)
