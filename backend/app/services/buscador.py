"""MÓDULO A: buscador de negocios con OpenStreetMap.

Usa dos servicios gratuitos y legales, sin claves ni tarjeta:

1. Nominatim: convierte "barrio, ciudad" en coordenadas.
2. Overpass: devuelve los comercios cercanos a esas coordenadas.

Ambos exigen identificarse con un User-Agent y no abusar del servicio.
Si no hay internet, existe el modo simulación.
"""

from __future__ import annotations

import re

import httpx
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.config import settings
from app.models.negocio import Negocio
from app.schemas.busqueda import BusquedaEntrada
from app.schemas.negocio import NegocioCrear
from app.services.exportacion_excel import guardar_excel_negocios
from app.services.negocios import (
    buscar_duplicado,
    completar_datos_faltantes,
    crear_negocio,
    preparar_valores,
)
from app.services.normalizacion import normalizar_texto

CABECERAS = {"User-Agent": "AgenciaWebIA/0.1 (herramienta local de prospeccion)"}

# Se prueban en orden: el primero que responda gana.
SERVIDORES_OVERPASS = [
    "https://maps.mail.ru/osm/tools/overpass/api/interpreter",
    "https://overpass.kumi.systems/api/interpreter",
    "https://overpass-api.de/api/interpreter",
]

# Categoría en español -> etiquetas de OpenStreetMap.
# (clave, valor) y None significa "cualquier valor de esa clave".
CATEGORIAS: dict[str, list[tuple[str, str | None]]] = {
    "Restaurante": [("amenity", "restaurant")],
    "Cafetería": [("amenity", "cafe")],
    "Barbería": [("shop", "hairdresser")],
    "Peluquería": [("shop", "beauty"), ("shop", "hairdresser")],
    "Gimnasio": [("leisure", "fitness_centre")],
    "Inmobiliaria": [("office", "estate_agent")],
    "Tienda de mascotas": [("shop", "pet")],
    "Veterinaria": [("amenity", "veterinary")],
    "Panadería": [("shop", "bakery")],
    "Farmacia": [("amenity", "pharmacy")],
    "Supermercado": [("shop", "supermarket")],
    "Hotel": [("tourism", "hotel")],
    "Heladería": [("amenity", "ice_cream")],
    "Carnicería": [("shop", "butcher")],
    "Ferretería": [("shop", "hardware")],
    "Librería": [("shop", "books")],
    "Tienda de ropa": [("shop", "clothes")],
    "Óptica": [("shop", "optician")],
    "Joyería": [("shop", "jewelry")],
    "Florería": [("shop", "florist")],
    "Taller mecánico": [("shop", "car_repair")],
    "Lavandería": [("shop", "laundry")],
    "Cerrajería": [("shop", "locksmith")],
    "Dentista": [("amenity", "dentist")],
    "Agencia de viajes": [("shop", "travel_agency")],
    "Estudio jurídico": [("office", "lawyer")],
    "Contador": [("office", "accountant")],
    "Todos los comercios": [("shop", None)],
}

# Para adivinar la categoría de resultados cuando se busca "Todos".
_ETIQUETA_POR_TAG = {
    (clave, valor): etiqueta
    for etiqueta, tags in CATEGORIAS.items()
    if etiqueta != "Todos los comercios"
    for clave, valor in tags
    if valor is not None
}


class ErrorBuscador(Exception):
    """Error con un mensaje ya listo para mostrar al usuario."""


# --------------------------------------------------------------------------
# 1. Ubicar el lugar
# --------------------------------------------------------------------------


def geocodificar(ciudad: str, barrio: str) -> tuple[float, float, str]:
    """Devuelve (latitud, longitud, nombre del lugar encontrado)."""
    intentos = []
    if barrio.strip():
        intentos.append(f"{barrio.strip()}, {ciudad.strip()}, {settings.pais}")
    intentos.append(f"{ciudad.strip()}, {settings.pais}")

    for consulta in intentos:
        try:
            respuesta = httpx.get(
                "https://nominatim.openstreetmap.org/search",
                params={"q": consulta, "format": "json", "limit": 1},
                headers=CABECERAS,
                timeout=25,
            )
            respuesta.raise_for_status()
            resultados = respuesta.json()
        except httpx.HTTPError as error:
            raise ErrorBuscador(
                "No se pudo conectar con OpenStreetMap para ubicar el lugar. "
                "Revisa tu internet o marca 'Modo simulación'."
            ) from error

        if resultados:
            primero = resultados[0]
            return (
                float(primero["lat"]),
                float(primero["lon"]),
                primero.get("display_name", consulta),
            )

    raise ErrorBuscador(
        f"No se encontró el lugar '{barrio or ciudad}'. "
        "Prueba escribiendo solo la ciudad (por ejemplo: Montevideo)."
    )


# --------------------------------------------------------------------------
# 2. Buscar comercios cercanos
# --------------------------------------------------------------------------


def _filtro(tag: tuple[str, str | None]) -> str:
    clave, valor = tag
    if valor is None:
        return f'["{clave}"]'
    return f'["{clave}"="{valor}"]'


def construir_consulta(
    filtros: list[tuple[str, str | None]],
    lat: float,
    lon: float,
    radio_metros: int,
    cantidad: int,
) -> str:
    partes = []
    for tag in filtros:
        etiqueta = _filtro(tag)
        partes.append(f"node{etiqueta}(around:{radio_metros},{lat},{lon});")
        partes.append(f"way{etiqueta}(around:{radio_metros},{lat},{lon});")

    return (
        "[out:json][timeout:30];"
        f"({''.join(partes)});"
        f"out center {cantidad};"
    )


def consultar_overpass(consulta: str) -> list[dict]:
    """Prueba los servidores en orden hasta que uno funcione."""
    ultimo_error: Exception | None = None

    for servidor in SERVIDORES_OVERPASS:
        try:
            respuesta = httpx.post(
                servidor,
                data={"data": consulta},
                headers=CABECERAS,
                timeout=45,
            )
            respuesta.raise_for_status()
            return respuesta.json().get("elements", [])
        except (httpx.HTTPError, ValueError) as error:
            ultimo_error = error
            continue

    raise ErrorBuscador(
        "Los servidores de OpenStreetMap no respondieron. "
        "Suele pasar cuando están saturados: intenta de nuevo en un minuto "
        "o marca 'Modo simulación'."
    ) from ultimo_error


def _categoria_inferida(tags: dict) -> str:
    for clave, valor in (("amenity", tags.get("amenity")), ("shop", tags.get("shop")),
                         ("office", tags.get("office")), ("leisure", tags.get("leisure")),
                         ("tourism", tags.get("tourism"))):
        if valor:
            etiqueta = _ETIQUETA_POR_TAG.get((clave, valor))
            if etiqueta:
                return etiqueta
    return tags.get("shop") or tags.get("amenity") or tags.get("office") or "Comercio"


_PAGOS_OSM = {
    "credit_cards": "Tarjetas de crédito",
    "debit_cards": "Tarjetas de débito",
    "cash": "Efectivo",
    "contactless": "Pago sin contacto",
    "apple_pay": "Apple Pay",
    "google_pay": "Google Pay",
    "cheque": "Cheque",
    "cheques": "Cheque",
    "pix": "Pix",
    "transferencia": "Transferencia",
}

_SERVICIOS_OSM = {
    "takeaway": "Para llevar",
    "delivery": "Delivery",
    "outdoor_seating": "Mesas al aire libre",
    "indoor_seating": "Salón interior",
    "reservation": "Acepta reservas",
    "drive_through": "Auto servicio",
    "dogs": "Acepta mascotas",
    "air_conditioning": "Aire acondicionado",
    "smoking": "Zona de fumadores",
    "internet_access": "WiFi",
}


def _normalizar_red_social(valor: str, red: str) -> str:
    valor = str(valor or "").strip()
    if not valor:
        return ""
    if valor.startswith("@"):
        return f"https://{red}.com/{valor[1:]}"
    if re.match(r"^https?://", valor, re.I):
        return valor
    if "/" in valor or "." in valor:
        return "https://" + valor
    return f"https://{red}.com/{valor}"


def _medios_pago_osm(tags: dict) -> str:
    encontrados = []
    for clave, valor in tags.items():
        if not clave.startswith("payment:"):
            continue
        if str(valor).lower() not in ("yes", "only"):
            continue
        nombre = clave.split(":", 1)[1]
        etiqueta = _PAGOS_OSM.get(nombre, nombre.replace("_", " ").capitalize())
        if etiqueta not in encontrados:
            encontrados.append(etiqueta)
    return ", ".join(encontrados)


def _servicios_osm(tags: dict) -> str:
    encontrados = []
    for clave, etiqueta in _SERVICIOS_OSM.items():
        valor = str(tags.get(clave, "")).lower()
        if not valor:
            continue
        if clave == "internet_access":
            if valor in ("wlan", "yes", "wifi"):
                encontrados.append(etiqueta)
        elif clave == "smoking":
            if valor == "yes":
                encontrados.append(etiqueta)
        elif valor not in ("no", "false", "0"):
            encontrados.append(etiqueta)
    return ", ".join(encontrados)


def _accesibilidad_osm(tags: dict) -> str:
    valor = str(tags.get("wheelchair", "")).lower()
    if valor == "yes":
        texto = "Accesible en silla de ruedas"
    elif valor == "limited":
        texto = "Accesibilidad limitada"
    elif valor == "no":
        texto = "No accesible en silla de ruedas"
    else:
        texto = ""
    if str(tags.get("toilets:wheelchair", "")).lower() == "yes":
        texto = f"{texto}; Baño accesible".strip("; ")
    return texto


def convertir_elemento(
    elemento: dict,
    categoria_buscada: str,
    ciudad: str,
    barrio: str,
) -> dict | None:
    """Convierte un resultado de Overpass al formato de nuestra base de datos."""
    tags = elemento.get("tags") or {}
    nombre = tags.get("name") or tags.get("brand")
    if not nombre:
        return None

    calle = tags.get("addr:street", "")
    numero = tags.get("addr:housenumber", "")
    direccion = f"{calle} {numero}".strip()

    centro = elemento.get("center") or {}
    lat = elemento.get("lat", centro.get("lat"))
    lon = elemento.get("lon", centro.get("lon"))

    web = tags.get("website") or tags.get("contact:website") or ""
    telefono = tags.get("phone") or tags.get("contact:phone") or ""
    correo = tags.get("email") or tags.get("contact:email") or ""
    instagram = _normalizar_red_social(
        tags.get("contact:instagram") or tags.get("instagram") or "", "instagram"
    )
    facebook = _normalizar_red_social(
        tags.get("contact:facebook") or tags.get("facebook") or "", "facebook"
    )
    redes_extra = "\n".join(
        url
        for url in (
            _normalizar_red_social(tags.get("contact:twitter") or tags.get("twitter") or "", "twitter"),
            _normalizar_red_social(tags.get("contact:tiktok") or tags.get("tiktok") or "", "tiktok"),
            _normalizar_red_social(tags.get("contact:youtube") or tags.get("youtube") or "", "youtube"),
            _normalizar_red_social(tags.get("contact:linkedin") or tags.get("linkedin") or "", "linkedin"),
        )
        if url
    )

    categoria = (
        categoria_buscada
        if categoria_buscada != "Todos los comercios"
        else _categoria_inferida(tags)
    )

    if web:
        nota = "Detectado en OpenStreetMap. Tiene página web: falta revisar su calidad."
        potencial = "desconocido"
    else:
        nota = "Detectado en OpenStreetMap. NO tiene página web."
        potencial = "alto"

    return {
        "nombre": nombre,
        "categoria": categoria,
        "direccion": direccion,
        "ciudad": tags.get("addr:city") or ciudad,
        "barrio": tags.get("addr:suburb") or barrio,
        "telefono": telefono,
        "correo": correo,
        "sitio_web": web,
        "latitud": float(lat) if lat is not None else None,
        "longitud": float(lon) if lon is not None else None,
        "horarios": tags.get("opening_hours", ""),
        "fuente": "openstreetmap",
        "fuente_id": f"{elemento.get('type', 'node')}/{elemento.get('id')}",
        "estado_analisis": "pendiente",
        "potencial": potencial,
        "notas": nota,
        "instagram": instagram,
        "facebook": facebook,
        "redes_extra": redes_extra,
        "whatsapp_web": tags.get("contact:whatsapp") or tags.get("whatsapp") or "",
        "tipo_cocina": tags.get("cuisine", ""),
        "medios_pago": _medios_pago_osm(tags),
        "accesibilidad": _accesibilidad_osm(tags),
        "servicios": _servicios_osm(tags),
    }


# --------------------------------------------------------------------------
# 3. Modo simulación (sin internet)
# --------------------------------------------------------------------------

_NOMBRES_SIMULACION = {
    "Restaurante": ["Lo de Marta", "Parrilla El Tano", "Bodegón La Esquina", "Sabor Criollo", "La Cocina de Ana"],
    "Cafetería": ["Café de la Plaza", "Barista & Co", "El Rincón del Café", "Café Central", "Aroma"],
    "Barbería": ["Barbería Don Pedro", "El Clásico Barber", "Cortes del Barrio", "Barber Shop 22", "Estilo Urbano"],
    "Gimnasio": ["Fuerza Total", "Gimnasio del Barrio", "Iron Gym", "Movimiento", "Energía Fitness"],
    "Inmobiliaria": ["Casas del Sur", "Propiedades del Oeste", "Hogar Ideal", "Raíces Inmobiliaria", "Norte Propiedades"],
    "Tienda de mascotas": ["Huellitas", "Mundo Animal", "Pet Shop del Barrio", "Colita Feliz", "Amigos Peludos"],
}
_NOMBRES_GENERICOS = ["Comercio Uno", "Comercio Dos", "La Esquina", "El Vecino", "Familia"]

_CALLES = ["Av. Rivadavia", "Av. Corrientes", "Av. Santa Fe", "Av. Cabildo", "Av. Belgrano"]


def _codigo_categoria(categoria: str) -> int:
    """Número estable por categoría, para que los teléfonos no choquen entre sí."""
    try:
        return list(CATEGORIAS).index(categoria)
    except ValueError:
        return len(CATEGORIAS)


def resultados_simulados(datos: BusquedaEntrada, lat: float, lon: float) -> list[dict]:
    """Genera resultados ficticios estables (los mismos nombres siempre)."""
    nombres = _NOMBRES_SIMULACION.get(datos.categoria, _NOMBRES_GENERICOS)
    codigo_categoria = _codigo_categoria(datos.categoria)
    resultados: list[dict] = []

    for indice in range(min(datos.cantidad, len(nombres) * 4)):
        nombre = f"{nombres[indice % len(nombres)]}"
        if indice >= len(nombres):
            nombre = f"{nombre} {indice // len(nombres) + 1}"

        tiene_web = indice % 3 == 0
        numero = 100 + indice * 25

        resultados.append(
            {
                "nombre": nombre,
                "categoria": datos.categoria
                if datos.categoria != "Todos los comercios"
                else "Comercio",
                "direccion": f"{_CALLES[indice % len(_CALLES)]} {numero}",
                "ciudad": datos.ciudad,
                "barrio": datos.barrio,
                # El bloque por categoría evita que dos rubros compartan teléfono
                # (la deduplicación por teléfono es correcta y los rechazaría).
                "telefono": f"+598 99 {300 + codigo_categoria * 10:03d} {indice:03d}",
                "sitio_web": f"https://{normalizar_texto(nombre).replace(' ', '-')}.example.com"
                if tiene_web
                else "",
                "latitud": lat + indice * 0.0005,
                "longitud": lon + indice * 0.0005,
                "horarios": "Lun a Sáb 09:00-19:00",
                "fuente": "simulacion",
                "fuente_id": f"sim-{datos.categoria}-{indice}",
                "estado_analisis": "pendiente",
                "potencial": "desconocido" if tiene_web else "alto",
                "notas": "Dato de SIMULACIÓN (no es un negocio real).",
            }
        )

    return resultados


# --------------------------------------------------------------------------
# 4. Guardar en la base de datos
# --------------------------------------------------------------------------


def guardar_resultados(
    db: Session, resultados: list[dict]
) -> tuple[int, int, int, list[Negocio]]:
    """Guarda negocios nuevos y completa datos vacíos de los existentes.

    Devuelve (nuevos, duplicados, actualizados, guardados).
    """
    nuevos = 0
    duplicados = 0
    actualizados = 0
    guardados: list[Negocio] = []

    for registro in resultados:
        datos = NegocioCrear(**registro)

        existente = buscar_duplicado(db, preparar_valores(datos))
        if existente:
            duplicados += 1
            if completar_datos_faltantes(db, existente, datos):
                actualizados += 1
            guardados.append(existente)
            continue

        try:
            guardados.append(crear_negocio(db, datos))
            nuevos += 1
        except IntegrityError:
            db.rollback()
            # Solo lo contamos como duplicado si realmente existe; si no, es un
            # error de verdad y debe verse, no esconderse.
            duplicado_real = buscar_duplicado(db, preparar_valores(datos))
            if duplicado_real is None:
                raise
            duplicados += 1
            if completar_datos_faltantes(db, duplicado_real, datos):
                actualizados += 1
            guardados.append(duplicado_real)

    return nuevos, duplicados, actualizados, guardados


def buscar(db: Session, datos: BusquedaEntrada) -> dict:
    """Realiza la búsqueda completa: ubicar, consultar y guardar."""
    lat, lon, etiqueta = geocodificar(datos.ciudad, datos.barrio)

    if datos.simular:
        resultados = resultados_simulados(datos, lat, lon)
        modo = "simulacion"
    else:
        filtros = CATEGORIAS.get(datos.categoria, [("amenity", "restaurant")])
        consulta = construir_consulta(
            filtros,
            lat=lat,
            lon=lon,
            radio_metros=int(datos.radio_km * 1000),
            cantidad=datos.cantidad,
        )
        elementos = consultar_overpass(consulta)

        vistos: set[str] = set()
        resultados = []
        for elemento in elementos:
            registro = convertir_elemento(elemento, datos.categoria, datos.ciudad, datos.barrio)
            if not registro:
                continue
            identificador = registro["fuente_id"]
            if identificador in vistos:
                continue
            vistos.add(identificador)
            resultados.append(registro)
        modo = "openstreetmap"

    nuevos, duplicados, actualizados, guardados = guardar_resultados(
        db, resultados
    )

    excel_actualizado = True
    try:
        guardar_excel_negocios(db)
    except OSError:
        # Si el Excel está abierto o bloqueado, la búsqueda igual quedó guardada.
        excel_actualizado = False

    return {
        "modo": modo,
        "lugar": etiqueta,
        "centro": {"lat": lat, "lon": lon, "etiqueta": etiqueta},
        "encontrados": len(resultados),
        "nuevos": nuevos,
        "duplicados": duplicados,
        "actualizados": actualizados,
        "excel_actualizado": excel_actualizado,
        "negocios": guardados,
    }
