"""Datos gratis para las fichas con TomTom Places Search API y Geoapify.

- TomTom (Orbis Maps, Places Search API): plan gratis sin tarjeta; aporta
  teléfono, sitio web, horarios, dirección, ubicación y categorías.
- Geoapify: plan gratis sin tarjeta basado en OpenStreetMap; aporta teléfono,
  correo electrónico, sitio web, horarios, dirección, ubicación y categorías.
  En su plan gratis se exige atribución (Powered by Geoapify + OpenStreetMap).

Ninguno de los dos entrega estrellas, reseñas ni fotos: eso queda para el
conector opcional de Google Places. Todo se guarda en las columnas externas
(`*_google`) para no pisar los datos base ni las claves de duplicados.
"""

import json
import math
from datetime import date, datetime, timezone

import httpx

from app.config import settings
from app.models.negocio import Negocio
from app.services.normalizacion import normalizar_texto

URL_TOMTOM = "https://api.tomtom.com/maps/orbis/places/discover"
URL_GEOAPIFY_GEOCODIFICAR = "https://api.geoapify.com/v1/geocode/search"
URL_GEOAPIFY_DETALLE = "https://api.geoapify.com/v2/place-details"
TIEMPO_LIMITE = 20.0

CAMPOS_TOMTOM = (
    "results(id,type,title,subtitles,position,address,contacts,openingHours,"
    "poiTypes,poiBrands,timeZones,distanceInMeters)"
)

CODIGOS_PAIS = {"uruguay": "UY", "argentina": "AR"}
CODIGOS_PAIS_GEO = {"uruguay": "uy", "argentina": "ar"}
DIAS_SEMANA = ["lun", "mar", "mié", "jue", "vie", "sáb", "dom"]

ETIQUETAS_PROVEEDOR = {
    "google_places": "Google Places",
    "tomtom": "TomTom",
    "geoapify": "Geoapify",
    "tomtom_geoapify": "TomTom + Geoapify",
}


class ErrorDatosGratis(Exception):
    """Error con mensaje claro para el usuario y código HTTP sugerido."""

    def __init__(self, mensaje: str, codigo: int = 400) -> None:
        super().__init__(mensaje)
        self.mensaje = mensaje
        self.codigo = codigo


def tomtom_configurado() -> bool:
    return bool(settings.tomtom_api_key.strip())


def geoapify_configurado() -> bool:
    return bool(settings.geoapify_api_key.strip())


def _pais_actual() -> str:
    return (settings.pais or "Uruguay").strip().lower()


def _pais_negocio(negocio: Negocio) -> str:
    """Detecta Uruguay o Argentina según la ciudad/dirección del negocio."""
    texto = " ".join(
        parte or ""
        for parte in (negocio.ciudad, negocio.barrio, negocio.direccion)
    ).lower()
    if "buenos aires" in texto or "argentina" in texto or "caba" in texto:
        return "argentina"
    if "montevideo" in texto or "uruguay" in texto:
        return "uruguay"
    return _pais_actual()


def _coordenadas(negocio: Negocio) -> tuple[float | None, float | None]:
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
    return latitud, longitud


def _primero(valor):
    if isinstance(valor, (list, tuple)):
        for item in valor:
            if item:
                return item
        return ""
    return valor or ""


def _texto_limpio(valor) -> str:
    return str(valor or "").strip()


_PALABRAS_GENERICAS = {
    "de", "del", "la", "el", "los", "las", "y", "e", "o", "en", "a",
    "restaurante", "restaurant", "bar", "cafe", "cafeteria", "panaderia",
    "pizzeria", "parrilla", "rotiseria", "tienda", "store", "shop",
    "gourmet", "steakhouse", "pizzas", "pizza", "burger", "burguer",
}


def _tokens_nombre(texto: str) -> set[str]:
    normalizado = normalizar_texto(texto)
    tokens = {t for t in normalizado.split() if len(t) >= 2}
    relevantes = {t for t in tokens if t not in _PALABRAS_GENERICAS}
    return relevantes or tokens


def _coincide_nombre(nombre_buscado: str, titulo_candidato: str) -> bool:
    """Evita aceptar el resultado de otro negocio con nombre parecido."""
    a = normalizar_texto(nombre_buscado)
    b = normalizar_texto(titulo_candidato)
    if not a or not b:
        return False
    if a == b or a in b or b in a:
        return True
    return bool(_tokens_nombre(nombre_buscado) & _tokens_nombre(titulo_candidato))


def _distancia_metros(
    lat1: float, lon1: float, lat2: float, lon2: float
) -> float:
    radio_tierra = 6371000.0
    phi1, phi2 = math.radians(lat1), math.radians(lat2)
    dphi = math.radians(lat2 - lat1)
    dlambda = math.radians(lon2 - lon1)
    a = (
        math.sin(dphi / 2) ** 2
        + math.cos(phi1) * math.cos(phi2) * math.sin(dlambda / 2) ** 2
    )
    return 2 * radio_tierra * math.atan2(math.sqrt(a), math.sqrt(1 - a))


def mapear_tomtom(resultado: dict) -> dict:
    """Convierte un resultado de TomTom Discover en datos simples."""
    telefonos: list[str] = []
    sitios: list[str] = []
    for contacto in resultado.get("contacts") or []:
        for telefono in contacto.get("phones") or []:
            if str(telefono).strip():
                telefonos.append(str(telefono).strip())
        for sitio in contacto.get("websites") or []:
            if str(sitio).strip():
                sitios.append(str(sitio).strip())

    direccion_datos = resultado.get("address") or {}
    calle = " ".join(
        parte
        for parte in (
            _texto_limpio(direccion_datos.get("street")),
            _texto_limpio(direccion_datos.get("houseNumber")),
        )
        if parte
    )
    partes_direccion = [
        calle,
        _texto_limpio(direccion_datos.get("neighborhood")),
        _texto_limpio(direccion_datos.get("municipalitySubdivision")),
        _texto_limpio(direccion_datos.get("municipality")),
        _texto_limpio(direccion_datos.get("countrySubdivision")),
        _texto_limpio(direccion_datos.get("postalCode")),
        _texto_limpio(direccion_datos.get("country")),
    ]
    direccion = ""
    vistos: set[str] = set()
    for parte in partes_direccion:
        if parte and parte.casefold() not in vistos:
            vistos.add(parte.casefold())
            direccion = f"{direccion}, {parte}" if direccion else parte

    tipos = []
    for tipo in resultado.get("poiTypes") or []:
        nombre = _texto_limpio(tipo.get("name"))
        if nombre and nombre not in tipos:
            tipos.append(nombre)
    categoria = ""
    for tipo in resultado.get("poiTypes") or []:
        if tipo.get("role") == "preferred" and tipo.get("name"):
            categoria = _texto_limpio(tipo.get("name"))
            break
    if not categoria and tipos:
        categoria = tipos[0]

    posicion = resultado.get("position") or {}
    coordenadas = posicion.get("coordinates") or []
    longitud = coordenadas[0] if len(coordenadas) >= 2 else None
    latitud = coordenadas[1] if len(coordenadas) >= 2 else None

    lineas_horario: list[str] = []
    dias = sorted(
        resultado.get("openingHours") or [],
        key=lambda item: str(item.get("date") or ""),
    )
    for dia in dias:
        fecha_texto = str(dia.get("date") or "")
        etiqueta = fecha_texto
        try:
            fecha = date.fromisoformat(fecha_texto)
            etiqueta = f"{DIAS_SEMANA[fecha.weekday()]} {fecha_texto}"
        except ValueError:
            pass
        rangos = []
        for rango in dia.get("timeRanges") or []:
            inicio = _texto_limpio(rango.get("start"))
            fin = _texto_limpio(rango.get("end"))
            if inicio or fin:
                rangos.append(f"{inicio}–{fin}".strip("–"))
        if rangos:
            lineas_horario.append(f"{etiqueta}: {', '.join(rangos)}")
        else:
            lineas_horario.append(f"{etiqueta}: cerrado")

    return {
        "telefono": telefonos[0] if telefonos else "",
        "sitio_web": sitios[0] if sitios else "",
        "direccion": direccion,
        "categoria": categoria,
        "latitud": latitud,
        "longitud": longitud,
        "tipos": ", ".join(tipos[:8]),
        "horarios": "\n".join(lineas_horario),
        "resumen": "",
        "email": "",
        "resenas": [],
        "calificacion": None,
        "total_resenas": 0,
    }


def mapear_geoapify(feature: dict) -> dict:
    """Convierte un feature de Place Details de Geoapify en datos simples."""
    props = feature.get("properties") or {}
    contacto = props.get("contact") or {}

    telefono = _primero(contacto.get("phone"))
    email = _primero(contacto.get("email"))
    sitio = _primero(props.get("website"))

    categorias = props.get("categories") or props.get("category") or []
    if isinstance(categorias, str):
        categorias = [categorias]
    if not isinstance(categorias, list):
        categorias = []
    categorias = [str(cat).strip() for cat in categorias if str(cat).strip()]
    categoria = ""
    if categorias:
        ultima = categorias[0].split(".")[-1].replace("_", " ")
        categoria = ultima[:1].upper() + ultima[1:]

    direccion = _texto_limpio(props.get("formatted"))
    if not direccion:
        direccion = ", ".join(
            parte
            for parte in (
                _texto_limpio(props.get("address_line1")),
                _texto_limpio(props.get("address_line2")),
            )
            if parte
        )

    latitud = props.get("lat")
    longitud = props.get("lon")
    geometria = feature.get("geometry") or {}
    coordenadas = geometria.get("coordinates")
    if (
        (latitud is None or longitud is None)
        and geometria.get("type") == "Point"
        and isinstance(coordenadas, list)
        and len(coordenadas) >= 2
    ):
        longitud, latitud = coordenadas[0], coordenadas[1]

    return {
        "telefono": _texto_limpio(telefono),
        "sitio_web": _texto_limpio(sitio),
        "direccion": direccion,
        "categoria": categoria,
        "latitud": latitud,
        "longitud": longitud,
        "tipos": ", ".join(categorias[:8]),
        "horarios": _texto_limpio(props.get("opening_hours")),
        "resumen": _texto_limpio(props.get("description")),
        "email": _texto_limpio(email),
        "resenas": [],
        "calificacion": None,
        "total_resenas": 0,
    }


def aplicar_datos_externos(
    negocio: Negocio,
    datos: dict,
    *,
    solo_vacios: bool = False,
    actualizar_email: bool = False,
) -> None:
    """Guarda los datos externos en las columnas *_google de la ficha."""

    def asignar(campo: str, valor, forzar: bool = False) -> None:
        if valor is None or valor == "" or valor == []:
            return
        if solo_vacios and not forzar and getattr(negocio, campo):
            return
        setattr(negocio, campo, valor)

    asignar("telefono_google", datos.get("telefono"))
    asignar("sitio_web_google", datos.get("sitio_web"))
    asignar("direccion_google", datos.get("direccion"))
    asignar("categoria_google", datos.get("categoria"))
    asignar("latitud_google", datos.get("latitud"))
    asignar("longitud_google", datos.get("longitud"))
    asignar("tipos_google", datos.get("tipos"))
    asignar("horarios_google", datos.get("horarios"))
    asignar("resumen_google", datos.get("resumen"))
    asignar("calificacion_google", datos.get("calificacion"))
    if datos.get("total_resenas"):
        asignar("total_resenas_google", datos.get("total_resenas"))
    if datos.get("resenas"):
        asignar(
            "resenas_google_json",
            json.dumps(datos["resenas"], ensure_ascii=False),
        )
    asignar("foto_google", datos.get("foto"))
    asignar("foto_google_autor", datos.get("foto_autor"))
    if actualizar_email and datos.get("email"):
        # El correo solo lo aporta Geoapify; si viene, se actualiza.
        asignar("correo_google", datos["email"], forzar=True)


def _error_tomtom(respuesta: httpx.Response) -> str:
    detalle = ""
    try:
        datos = respuesta.json()
        detalle = str(
            (datos.get("detailedError") or {}).get("message") or ""
        ).strip()
    except ValueError:
        pass
    mensaje = f"TomTom rechazó la consulta (HTTP {respuesta.status_code}). Revisá TOMTOM_API_KEY."
    return f"{mensaje} {detalle}".strip()


def _error_geoapify(respuesta: httpx.Response) -> str:
    detalle = ""
    try:
        datos = respuesta.json()
        detalle = str(datos.get("message") or datos.get("error") or "").strip()
    except ValueError:
        pass
    mensaje = (
        "Geoapify rechazó la consulta "
        f"(HTTP {respuesta.status_code}). Revisá GEOAPIFY_API_KEY."
    )
    return f"{mensaje} {detalle}".strip()


def _elegir_resultado_tomtom(
    negocio: Negocio, resultados: list[dict]
) -> dict | None:
    """Elige un resultado de TomTom que coincida en nombre y ubicación."""
    lat_negocio, lon_negocio = _coordenadas(negocio)
    candidatos: list[tuple[float, dict]] = []
    for item in resultados:
        if item.get("type") not in (None, "poi"):
            continue
        if not _coincide_nombre(negocio.nombre, str(item.get("title") or "")):
            continue
        posicion = item.get("position") or {}
        coordenadas = posicion.get("coordinates") or []
        distancia = 0.0
        if (
            lat_negocio is not None
            and lon_negocio is not None
            and len(coordenadas) >= 2
        ):
            try:
                distancia = _distancia_metros(
                    float(lat_negocio),
                    float(lon_negocio),
                    float(coordenadas[1]),
                    float(coordenadas[0]),
                )
            except (TypeError, ValueError):
                distancia = 0.0
            # Si conocemos las coordenadas reales, descartamos resultados lejanos.
            if distancia > 800:
                continue
        candidatos.append((distancia, item))
    if not candidatos:
        return None
    candidatos.sort(key=lambda par: par[0])
    return candidatos[0][1]


def _consultar_tomtom(negocio: Negocio) -> dict:
    if not tomtom_configurado():
        raise ErrorDatosGratis(
            "Falta configurar TOMTOM_API_KEY en backend/.env."
        )

    pais = _pais_negocio(negocio)
    nombre_pais = "Argentina" if pais == "argentina" else settings.pais
    consultas = []
    for partes in (
        (
            negocio.nombre,
            negocio.direccion or negocio.direccion_google,
            negocio.barrio,
            negocio.ciudad,
            nombre_pais,
        ),
        (negocio.nombre, negocio.ciudad, nombre_pais),
        (negocio.nombre,),
    ):
        consulta = ", ".join(parte for parte in partes if parte)
        if consulta and consulta not in consultas:
            consultas.append(consulta)

    latitud, longitud = _coordenadas(negocio)
    cabeceras = {
        "TomTom-Api-Key": settings.tomtom_api_key.strip(),
        "TomTom-Api-Version": "3",
        "Attributes": CAMPOS_TOMTOM,
        "Accept-Language": "es",
        "Content-Type": "application/json",
    }

    try:
        with httpx.Client(timeout=TIEMPO_LIMITE) as cliente:
            for consulta in consultas:
                cuerpo: dict = {
                    "query": consulta,
                    "maxResults": 5,
                    "filters": {
                        "types": ["poi"],
                        "countryCodesIso2": [CODIGOS_PAIS.get(pais, "UY")],
                    },
                }
                if latitud is not None and longitud is not None:
                    cuerpo["preferences"] = {
                        "geometry": {
                            "type": "point",
                            "coordinates": [longitud, latitud],
                        }
                    }
                respuesta = cliente.post(
                    URL_TOMTOM, headers=cabeceras, json=cuerpo
                )
                if respuesta.status_code >= 400:
                    # Si la clave falla no tiene sentido seguir probando.
                    if respuesta.status_code in (401, 403):
                        raise ErrorDatosGratis(_error_tomtom(respuesta), 502)
                    continue
                resultados = respuesta.json().get("results") or []
                elegido = _elegir_resultado_tomtom(negocio, resultados)
                if elegido:
                    return mapear_tomtom(elegido)
    except httpx.HTTPError:
        raise ErrorDatosGratis(
            "No se pudo conectar con TomTom. Revisá tu conexión a internet.",
            502,
        )

    raise ErrorDatosGratis(
        "TomTom no encontró este negocio con un resultado que coincida en "
        "nombre y ubicación. Revisá los datos con «Editar datos».",
        404,
    )


def _consultar_geoapify(negocio: Negocio) -> dict:
    if not geoapify_configurado():
        raise ErrorDatosGratis(
            "Falta configurar GEOAPIFY_API_KEY en backend/.env."
        )

    clave = settings.geoapify_api_key.strip()
    pais = _pais_negocio(negocio)
    codigo_pais = CODIGOS_PAIS_GEO.get(pais, "uy")
    nombre_pais = "Argentina" if pais == "argentina" else settings.pais
    latitud, longitud = _coordenadas(negocio)

    candidatos = [
        ", ".join(
            parte
            for parte in (
                negocio.nombre,
                negocio.direccion or negocio.direccion_google,
                negocio.barrio,
                negocio.ciudad,
                nombre_pais,
            )
            if parte
        ),
        ", ".join(
            parte
            for parte in (negocio.nombre, negocio.ciudad, nombre_pais)
            if parte
        ),
        ", ".join(parte for parte in (negocio.nombre, nombre_pais) if parte),
    ]
    consultas: list[str] = []
    for consulta in candidatos:
        if consulta and consulta not in consultas:
            consultas.append(consulta)

    try:
        with httpx.Client(timeout=TIEMPO_LIMITE) as cliente:
            place_id = ""
            ultimo_error = ""
            for texto in consultas:
                params = {
                    "text": texto,
                    "filter": f"countrycode:{codigo_pais}",
                    "lang": "es",
                    "limit": 1,
                    "format": "json",
                    "apiKey": clave,
                }
                if latitud is not None and longitud is not None:
                    params["bias"] = f"proximity:{longitud},{latitud}"
                respuesta = cliente.get(
                    URL_GEOAPIFY_GEOCODIFICAR, params=params
                )
                if respuesta.status_code >= 400:
                    ultimo_error = _error_geoapify(respuesta)
                    if respuesta.status_code in (401, 403):
                        raise ErrorDatosGratis(ultimo_error, 502)
                    continue
                resultados = respuesta.json().get("results") or []
                if resultados:
                    place_id = str(resultados[0].get("place_id") or "")
                    if place_id:
                        break

            if not place_id:
                if ultimo_error:
                    raise ErrorDatosGratis(ultimo_error, 502)
                raise ErrorDatosGratis(
                    "Geoapify no encontró este negocio. Revisá el nombre y la "
                    "dirección guardados, o completalos con «Editar datos».",
                    404,
                )

            respuesta_detalle = cliente.get(
                URL_GEOAPIFY_DETALLE,
                params={
                    "id": place_id,
                    "features": "details",
                    "lang": "es",
                    "apiKey": clave,
                },
            )
    except httpx.HTTPError:
        raise ErrorDatosGratis(
            "No se pudo conectar con Geoapify. Revisá tu conexión a internet.",
            502,
        )

    if respuesta_detalle.status_code >= 400:
        raise ErrorDatosGratis(_error_geoapify(respuesta_detalle), 502)

    features = respuesta_detalle.json().get("features") or []
    detalle = next(
        (
            feature
            for feature in features
            if (feature.get("properties") or {}).get("feature_type")
            == "details"
        ),
        features[0] if features else None,
    )
    if not detalle:
        raise ErrorDatosGratis(
            "Geoapify no devolvió detalles para este negocio.", 404
        )
    return mapear_geoapify(detalle)


def actualizar_datos_gratis(negocio: Negocio) -> tuple[list[str], list[str]]:
    """Consulta TomTom y/o Geoapify según las claves configuradas.

    Devuelve (proveedores usados, avisos). Si un proveedor falla y el otro
    responde, guarda lo del que funcionó y deja el aviso del que falló.
    """
    if not tomtom_configurado() and not geoapify_configurado():
        raise ErrorDatosGratis(
            "Falta configurar una clave gratis en backend/.env: "
            "TOMTOM_API_KEY y/o GEOAPIFY_API_KEY. Son gratis y sin tarjeta.",
            400,
        )

    proveedores: list[str] = []
    avisos: list[str] = []
    datos_tomtom = None
    datos_geoapify = None

    if tomtom_configurado():
        try:
            datos_tomtom = _consultar_tomtom(negocio)
            proveedores.append("TomTom")
        except ErrorDatosGratis as error:
            avisos.append(f"TomTom: {error.mensaje}")

    if geoapify_configurado():
        try:
            datos_geoapify = _consultar_geoapify(negocio)
            proveedores.append("Geoapify")
        except ErrorDatosGratis as error:
            avisos.append(f"Geoapify: {error.mensaje}")

    if not proveedores:
        raise ErrorDatosGratis(
            "No se pudieron obtener datos. " + " | ".join(avisos), 502
        )

    if datos_tomtom:
        aplicar_datos_externos(negocio, datos_tomtom)
    if datos_geoapify:
        aplicar_datos_externos(
            negocio,
            datos_geoapify,
            solo_vacios=True,
            actualizar_email=True,
        )

    proveedor_previo = negocio.proveedor_datos or ""
    usa_tomtom = "TomTom" in proveedores or "tomtom" in proveedor_previo
    usa_geoapify = "Geoapify" in proveedores or "geoapify" in proveedor_previo
    if usa_tomtom and usa_geoapify:
        negocio.proveedor_datos = "tomtom_geoapify"
    elif usa_tomtom:
        negocio.proveedor_datos = "tomtom"
    else:
        negocio.proveedor_datos = "geoapify"

    negocio.actualizado_google_en = datetime.now(timezone.utc)
    return proveedores, avisos
