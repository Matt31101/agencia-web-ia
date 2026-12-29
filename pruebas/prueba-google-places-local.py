"""Prueba local del mapeo de Google Places (sin internet ni clave).

Ejecutar desde la raíz:
    .\\.venv\\Scripts\\python.exe pruebas\\prueba-google-places-local.py
"""

import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ / "backend"))

from app.models.negocio import Negocio  # noqa: E402
from app.services.google_places import (  # noqa: E402
    _mapear_lugar,
    aplicar_datos_google,
)
from app.services.normalizacion import numero_whatsapp  # noqa: E402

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


lugar = {
    "id": "ChIJprueba123",
    "displayName": {"text": "Café de Prueba", "languageCode": "es"},
    "formattedAddress": "Av. Prueba 123, Montevideo, Uruguay",
    "location": {"latitude": -34.9, "longitude": -56.1},
    "googleMapsUri": "https://maps.google.com/?cid=123",
    "websiteUri": "https://cafeprueba.test",
    "internationalPhoneNumber": "+598 99 123 456",
    "rating": 4.6,
    "userRatingCount": 128,
    "regularOpeningHours": {
        "weekdayDescriptions": ["lunes: 09:00–18:00", "martes: 09:00–18:00"]
    },
    "priceLevel": "PRICE_LEVEL_MODERATE",
    "businessStatus": "OPERATIONAL",
    "primaryTypeDisplayName": {"text": "Cafetería"},
    "types": ["cafe", "restaurant"],
    "editorialSummary": {"text": "Café de especialidad en el centro."},
    "reviews": [
        {
            "authorAttribution": {"displayName": "Ana"},
            "rating": 5,
            "text": {"text": "Excelente atención."},
            "relativePublishTimeDescription": "hace 2 semanas",
            "publishTime": "2026-12-01T12:00:00Z",
        }
    ],
    "photos": [
        {
            "name": "places/ChIJprueba123/photos/abc",
            "authorAttributions": [{"displayName": "Foto Autor"}],
        }
    ],
}

datos = _mapear_lugar(lugar)
comprobar("Mapea place_id", datos["place_id"] == "ChIJprueba123")
comprobar("Mapea teléfono internacional", datos["telefono"] == "+598 99 123 456")
comprobar("Mapea dirección", datos["direccion"] == "Av. Prueba 123, Montevideo, Uruguay")
comprobar("Mapea sitio web", datos["sitio_web"] == "https://cafeprueba.test")
comprobar("Mapea latitud y longitud", datos["latitud"] == -34.9 and datos["longitud"] == -56.1)
comprobar("Mapea calificación y total de reseñas", datos["calificacion"] == 4.6 and datos["total_resenas"] == 128)
comprobar("Traduce nivel de precio", datos["nivel_precio"] == "Moderado")
comprobar("Traduce estado", datos["estado"] == "Operativo")
comprobar("Mapea categorías", "Cafetería" in datos["tipos"] and "cafe" in datos["tipos"])
comprobar("Mapea resumen editorial", datos["resumen"] == "Café de especialidad en el centro.")
comprobar("Une horarios por día", "lunes: 09:00–18:00" in datos["horarios"] and "martes" in datos["horarios"])
comprobar("Mapea reseña", len(datos["resenas"]) == 1 and datos["resenas"][0]["autor"] == "Ana")
comprobar("Mapea foto y autor", datos["foto"].endswith("/abc") and datos["foto_autor"] == "Foto Autor")

negocio = Negocio(
    nombre="Café de Prueba",
    direccion="",
    ciudad="Montevideo",
    telefono="",
    clave_unica="prueba",
)
aplicar_datos_google(negocio, datos)
comprobar("Aplica place_id a la ficha", negocio.google_place_id == "ChIJprueba123")
comprobar("Aplica teléfono de Google sin pisar el base", negocio.telefono == "" and negocio.telefono_google == "+598 99 123 456")
comprobar("La ficha expone reseñas como lista", len(negocio.resenas_google_detalle) == 1)
comprobar("WhatsApp usa el teléfono de Google si el base está vacío", negocio.whatsapp == "59899123456", negocio.whatsapp)
comprobar("Guarda fecha de actualización", negocio.actualizado_google_en is not None)

comprobar("Número WhatsApp ignora separadores y toma el primero", numero_whatsapp("099 123 456; 2706 9252") == "59899123456")
comprobar("Número WhatsApp respeta prefijo argentino", numero_whatsapp("+54 11 5555-1001") == "541155551001")

print()
if fallos == 0:
    print(f"  RESULTADO: {total}/{total} pruebas correctas.")
    sys.exit(0)
print(f"  RESULTADO: {fallos} de {total} pruebas fallaron.")
sys.exit(1)
