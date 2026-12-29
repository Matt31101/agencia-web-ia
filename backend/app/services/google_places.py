"""Conector opcional con Google Places API (New), sin scraping.

Trae datos oficiales de Google Maps para una ficha: teléfono, dirección,
ubicación, web, horarios, calificación, reseñas, precio, estado, categorías,
resumen y foto. Requiere `GOOGLE_PLACES_API_KEY` con facturación activada en
Google Cloud. Google Places no devuelve correo electrónico: ese dato se completa
a mano en la ficha.
"""

import json
from datetime import datetime, timezone

import httpx

from app.config import settings
from app.models.negocio import Negocio

URL_BASE = "https://places.googleapis.com/v1"
TIEMPO_LIMITE = 20.0

CAMPOS = [
    "id",
    "displayName",
    "formattedAddress",
    "location",
    "googleMapsUri",
    "websiteUri",
    "nationalPhoneNumber",
    "internationalPhoneNumber",
    "rating",
    "userRatingCount",
    "regularOpeningHours",
    "priceLevel",
    "businessStatus",
    "types",
    "primaryTypeDisplayName",
    "editorialSummary",
    "reviews",
    "photos",
]
CAMPOS_DETALLE = ",".join(CAMPOS)
CAMPOS_BUSQUEDA = ",".join(f"places.{campo}" for campo in CAMPOS)

ETIQUETAS_PRECIO = {
    "PRICE_LEVEL_FREE": "Gratis",
    "PRICE_LEVEL_INEXPENSIVE": "Económico",
    "PRICE_LEVEL_MODERATE": "Moderado",
    "PRICE_LEVEL_EXPENSIVE": "Caro",
    "PRICE_LEVEL_VERY_EXPENSIVE": "Muy caro",
}

ETIQUETAS_ESTADO = {
    "OPERATIONAL": "Operativo",
    "CLOSED_TEMPORARILY": "Cerrado temporalmente",
    "CLOSED_PERMANENTLY": "Cerrado permanentemente",
}


class ErrorGooglePlaces(Exception):
    """Error con mensaje claro para el usuario y código HTTP sugerido."""

    def __init__(self, mensaje: str, codigo: int = 400) -> None:
        super().__init__(mensaje)
        self.mensaje = mensaje
        self.codigo = codigo


def clave_configurada() -> bool:
    return bool(settings.google_places_api_key.strip())


def _texto_localizado(valor) -> str:
    if isinstance(valor, dict):
        return str(valor.get("text") or "").strip()
    return str(valor or "").strip()


def _mensaje_error_google(respuesta: httpx.Response) -> str:
    try:
        datos = respuesta.json()
        return str(datos.get("error", {}).get("message") or "").strip()
    except ValueError:
        return ""


def _mapear_lugar(lugar: dict) -> dict:
    """Convierte la respuesta de Google Places en valores simples en español."""
    ubicacion = lugar.get("location") or {}
    horario = lugar.get("regularOpeningHours") or {}
    dias = horario.get("weekdayDescriptions") or []

    resenas: list[dict] = []
    for resena in lugar.get("reviews") or []:
        autor = (resena.get("authorAttribution") or {}).get("displayName") or ""
        texto = resena.get("text")
        if isinstance(texto, dict):
            texto = texto.get("text") or ""
        resenas.append(
            {
                "autor": str(autor),
                "calificacion": resena.get("rating"),
                "texto": str(texto or ""),
                "fecha_relativa": str(
                    resena.get("relativePublishTimeDescription") or ""
                ),
                "fecha": str(resena.get("publishTime") or ""),
            }
        )

    tipos: list[str] = []
    principal = _texto_localizado(lugar.get("primaryTypeDisplayName"))
    if principal:
        tipos.append(principal)
    for tipo in lugar.get("types") or []:
        limpio = str(tipo).replace("_", " ").strip()
        if limpio and limpio.lower() not in {t.lower() for t in tipos}:
            tipos.append(limpio)

    fotos = lugar.get("photos") or []
    foto = ""
    foto_autor = ""
    if fotos:
        primera = fotos[0] or {}
        foto = str(primera.get("name") or "")
        atribuciones = primera.get("authorAttributions") or []
        if atribuciones:
            foto_autor = str((atribuciones[0] or {}).get("displayName") or "")

    precio = lugar.get("priceLevel") or ""
    estado = lugar.get("businessStatus") or ""

    return {
        "place_id": str(lugar.get("id") or ""),
        "google_maps_url": str(lugar.get("googleMapsUri") or ""),
        "telefono": str(
            lugar.get("internationalPhoneNumber")
            or lugar.get("nationalPhoneNumber")
            or ""
        ),
        "sitio_web": str(lugar.get("websiteUri") or ""),
        "direccion": str(lugar.get("formattedAddress") or ""),
        "categoria": principal,
        "latitud": ubicacion.get("latitude"),
        "longitud": ubicacion.get("longitude"),
        "calificacion": lugar.get("rating"),
        "total_resenas": int(lugar.get("userRatingCount") or 0),
        "nivel_precio": ETIQUETAS_PRECIO.get(precio, precio),
        "estado": ETIQUETAS_ESTADO.get(estado, estado),
        "tipos": ", ".join(tipos),
        "resumen": _texto_localizado(lugar.get("editorialSummary")),
        "horarios": "\n".join(str(dia) for dia in dias if dia),
        "resenas": resenas,
        "foto": foto,
        "foto_autor": foto_autor,
    }


def _consultar_lugar(negocio: Negocio) -> dict:
    """Busca la ficha en Google Places y devuelve el lugar encontrado."""
    if not clave_configurada():
        raise ErrorGooglePlaces(
            "Falta configurar GOOGLE_PLACES_API_KEY en backend/.env. "
            "Conseguí una clave de Google Places API (New) con facturación "
            "activada y reiniciá el backend."
        )

    clave = settings.google_places_api_key.strip()
    cabeceras_base = {"X-Goog-Api-Key": clave}

    try:
        with httpx.Client(timeout=TIEMPO_LIMITE) as cliente:
            if negocio.google_place_id:
                respuesta = cliente.get(
                    f"{URL_BASE}/places/{negocio.google_place_id}",
                    headers={**cabeceras_base, "X-Goog-FieldMask": CAMPOS_DETALLE},
                    params={"languageCode": "es"},
                )
                if respuesta.status_code >= 400:
                    detalle = _mensaje_error_google(respuesta)
                    raise ErrorGooglePlaces(
                        "Google Places rechazó la consulta"
                        + (f": {detalle}" if detalle else f" (HTTP {respuesta.status_code})"),
                        502,
                    )
                lugar = respuesta.json()
            else:
                partes = [
                    negocio.nombre,
                    negocio.direccion or negocio.direccion_google,
                    negocio.barrio,
                    negocio.ciudad,
                    settings.pais,
                ]
                consulta = ", ".join(parte for parte in partes if parte)
                cuerpo = {
                    "textQuery": consulta,
                    "languageCode": "es",
                    "pageSize": 1,
                }
                latitud = (
                    negocio.latitud
                    if negocio.latitud is not None
                    else negocio.latitud_google
                )
                longitud = (
                    negocio.longitud
                    if negocio.longitud is not None
                    else negocio.longitud_google
                )
                if latitud is not None and longitud is not None:
                    cuerpo["locationBias"] = {
                        "circle": {
                            "center": {
                                "latitude": latitud,
                                "longitude": longitud,
                            },
                            "radius": 1500.0,
                        }
                    }

                respuesta = cliente.post(
                    f"{URL_BASE}/places:searchText",
                    headers={
                        **cabeceras_base,
                        "X-Goog-FieldMask": CAMPOS_BUSQUEDA,
                        "Content-Type": "application/json",
                    },
                    json=cuerpo,
                )
                if respuesta.status_code >= 400:
                    detalle = _mensaje_error_google(respuesta)
                    raise ErrorGooglePlaces(
                        "Google Places rechazó la consulta"
                        + (f": {detalle}" if detalle else f" (HTTP {respuesta.status_code})"),
                        502,
                    )
                datos = respuesta.json()
                lugares = datos.get("places") or []
                if not lugares:
                    raise ErrorGooglePlaces(
                        "No se encontró este negocio en Google Maps. Revisá el "
                        "nombre y la dirección guardados, o agregá una dirección "
                        "antes de intentar de nuevo.",
                        404,
                    )
                lugar = lugares[0]
    except httpx.HTTPError:
        raise ErrorGooglePlaces(
            "No se pudo conectar con Google Places. Revisá tu conexión a "
            "internet e intentá de nuevo.",
            502,
        )

    return _mapear_lugar(lugar)


def aplicar_datos_google(negocio: Negocio, datos: dict) -> Negocio:
    """Guarda en la ficha los datos ya mapeados desde Google Places."""
    negocio.google_place_id = datos["place_id"] or negocio.google_place_id
    negocio.google_maps_url = datos["google_maps_url"] or negocio.google_maps_url
    negocio.telefono_google = datos["telefono"] or negocio.telefono_google
    negocio.sitio_web_google = datos["sitio_web"] or negocio.sitio_web_google
    negocio.direccion_google = datos["direccion"] or negocio.direccion_google
    negocio.categoria_google = datos["categoria"] or negocio.categoria_google
    negocio.latitud_google = (
        datos["latitud"]
        if datos["latitud"] is not None
        else negocio.latitud_google
    )
    negocio.longitud_google = (
        datos["longitud"]
        if datos["longitud"] is not None
        else negocio.longitud_google
    )
    negocio.calificacion_google = datos["calificacion"]
    negocio.total_resenas_google = datos["total_resenas"]
    negocio.nivel_precio_google = datos["nivel_precio"]
    negocio.estado_google = datos["estado"]
    negocio.tipos_google = datos["tipos"]
    negocio.resumen_google = datos["resumen"]
    negocio.horarios_google = datos["horarios"]
    negocio.resenas_google_json = json.dumps(datos["resenas"], ensure_ascii=False)
    negocio.foto_google = datos["foto"]
    negocio.foto_google_autor = datos["foto_autor"]
    negocio.proveedor_datos = "google_places"
    negocio.actualizado_google_en = datetime.now(timezone.utc)
    return negocio


def actualizar_desde_google(negocio: Negocio) -> Negocio:
    """Consulta Google Places y guarda los datos oficiales en la ficha."""
    return aplicar_datos_google(negocio, _consultar_lugar(negocio))


def obtener_foto_google(negocio: Negocio) -> tuple[bytes, str]:
    """Descarga la foto principal desde Google Places (la clave no se expone)."""
    if not clave_configurada():
        raise ErrorGooglePlaces(
            "Falta configurar GOOGLE_PLACES_API_KEY en backend/.env."
        )
    if not negocio.foto_google:
        raise ErrorGooglePlaces(
            "Este negocio no tiene foto de Google Maps. Primero usá "
            "«Actualizar desde Google Maps».",
            404,
        )

    url = f"{URL_BASE}/{negocio.foto_google}/media"
    try:
        respuesta = httpx.get(
            url,
            params={"maxWidthPx": 800, "key": settings.google_places_api_key.strip()},
            follow_redirects=True,
            timeout=TIEMPO_LIMITE,
        )
    except httpx.HTTPError:
        raise ErrorGooglePlaces(
            "No se pudo descargar la foto de Google Maps.", 502
        )
    if respuesta.status_code >= 400:
        detalle = _mensaje_error_google(respuesta)
        raise ErrorGooglePlaces(
            "Google Places no devolvió la foto"
            + (f": {detalle}" if detalle else f" (HTTP {respuesta.status_code})"),
            502,
        )
    tipo = respuesta.headers.get("content-type", "image/jpeg")
    return respuesta.content, tipo
