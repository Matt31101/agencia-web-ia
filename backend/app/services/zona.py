"""Análisis de competencia cercana con OpenStreetMap (Overpass), gratis.

Cuenta locales de la misma categoría a 300 m, 500 m y 1 km, calcula la
distancia al centro de la ciudad y lista los competidores más cercanos.
Requiere que el negocio tenga coordenadas.
"""

from __future__ import annotations

import json
import math
from datetime import datetime, timezone

import httpx

from app.models.negocio import Negocio
from app.services.buscador import (
    CABECERAS,
    CATEGORIAS,
    SERVIDORES_OVERPASS,
)
from app.services.normalizacion import normalizar_texto

TIEMPO_LIMITE = 30.0

CENTROS_CIUDAD = [
    ("montevideo", "Montevideo", -34.9011, -56.1645),
    ("buenos aires", "Buenos Aires", -34.6037, -58.3816),
    ("ciudad autonoma de buenos aires", "Buenos Aires", -34.6037, -58.3816),
]


class ErrorZona(Exception):
    """Error con mensaje claro para el usuario."""

    def __init__(self, mensaje: str, codigo: int = 400) -> None:
        super().__init__(mensaje)
        self.mensaje = mensaje
        self.codigo = codigo


def _distancia_metros(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    radio = 6371000.0
    phi1, phi2 = math.radians(lat1), math.radians(lat2)
    dphi = math.radians(lat2 - lat1)
    dlambda = math.radians(lon2 - lon1)
    a = (
        math.sin(dphi / 2) ** 2
        + math.cos(phi1) * math.cos(phi2) * math.sin(dlambda / 2) ** 2
    )
    return 2 * radio * math.atan2(math.sqrt(a), math.sqrt(1 - a))


def _coordenadas(negocio: Negocio) -> tuple[float | None, float | None]:
    lat = negocio.latitud if negocio.latitud is not None else negocio.latitud_google
    lon = (
        negocio.longitud
        if negocio.longitud is not None
        else negocio.longitud_google
    )
    return lat, lon


def _categoria_para_osm(negocio: Negocio) -> tuple[str, list[tuple[str, str | None]]]:
    categoria = (negocio.categoria or negocio.categoria_google or "").strip()
    if categoria in CATEGORIAS and categoria != "Todos los comercios":
        return categoria, CATEGORIAS[categoria]

    normalizada = normalizar_texto(categoria)
    if normalizada:
        for nombre, etiquetas in CATEGORIAS.items():
            if nombre == "Todos los comercios":
                continue
            clave = normalizar_texto(nombre)
            if clave and (clave in normalizada or normalizada in clave):
                return nombre, etiquetas

    # Categorías externas (por ejemplo "Cafetería/Pub"): primera palabra.
    primera = normalizada.split()[0] if normalizada else ""
    if primera:
        for nombre, etiquetas in CATEGORIAS.items():
            if primera in normalizar_texto(nombre):
                return nombre, etiquetas
    return categoria or "Comercio", []


def _consultar_overpass(consulta: str) -> dict:
    ultimo_error = None
    for servidor in SERVIDORES_OVERPASS:
        try:
            respuesta = httpx.post(
                servidor,
                data={"data": consulta},
                headers=CABECERAS,
                timeout=TIEMPO_LIMITE,
            )
            if respuesta.status_code == 200:
                return respuesta.json()
            ultimo_error = f"HTTP {respuesta.status_code}"
        except httpx.HTTPError as error:
            ultimo_error = type(error).__name__
    raise ErrorZona(
        "No se pudo consultar OpenStreetMap para analizar la zona "
        f"({ultimo_error or 'sin respuesta'}). Probá de nuevo en un minuto.",
        502,
    )


def _centro_mas_cercano(negocio: Negocio) -> tuple[str, float, float] | None:
    texto = " ".join(
        parte or ""
        for parte in (negocio.ciudad, negocio.barrio, negocio.direccion)
    ).lower()
    for clave, nombre, lat, lon in CENTROS_CIUDAD:
        if clave in texto:
            return nombre, lat, lon
    # Si no reconocemos la ciudad, no inventamos una distancia al centro.
    return None


def analizar_zona_negocio(negocio: Negocio) -> dict:
    lat, lon = _coordenadas(negocio)
    if lat is None or lon is None:
        raise ErrorZona(
            "Este negocio no tiene coordenadas; agregalas con «Editar datos» "
            "antes de analizar la zona.",
            400,
        )

    categoria, etiquetas = _categoria_para_osm(negocio)
    if etiquetas:
        filtros = []
        for clave, valor in etiquetas:
            if valor is None:
                filtros.append(f'nwr["{clave}"](around:1000,{lat},{lon});')
            else:
                filtros.append(f'nwr["{clave}"="{valor}"](around:1000,{lat},{lon});')
    else:
        filtros = [f'nwr["amenity"](around:1000,{lat},{lon});']

    consulta = (
        "[out:json][timeout:25];("
        + "".join(filtros)
        + ");out tags center;"
    )
    datos = _consultar_overpass(consulta)
    elementos = datos.get("elements") or []

    nombre_propio = normalizar_texto(negocio.nombre)
    competidores: list[tuple[float, str]] = []
    for elemento in elementos:
        tags = elemento.get("tags") or {}
        nombre = str(tags.get("name") or "").strip()
        if not nombre:
            continue
        centro = elemento.get("center") or {}
        lat_c = elemento.get("lat", centro.get("lat"))
        lon_c = elemento.get("lon", centro.get("lon"))
        if lat_c is None or lon_c is None:
            continue
        try:
            distancia = _distancia_metros(lat, lon, float(lat_c), float(lon_c))
        except (TypeError, ValueError):
            continue
        nombre_norm = normalizar_texto(nombre)
        # Excluir el propio negocio (mismo nombre y muy cerca, o mismo punto).
        if distancia < 10 or (
            distancia < 60 and nombre_propio and nombre_norm == nombre_propio
        ):
            continue
        competidores.append((distancia, nombre))

    competidores.sort(key=lambda par: par[0])
    conteo_300 = sum(1 for d, _ in competidores if d <= 300)
    conteo_500 = sum(1 for d, _ in competidores if d <= 500)
    conteo_1000 = len(competidores)
    cercanos = [
        {"nombre": nombre, "distancia_m": int(round(distancia))}
        for distancia, nombre in competidores[:5]
    ]

    centro = _centro_mas_cercano(negocio)
    distancia_centro = None
    centro_nombre = ""
    if centro:
        centro_nombre, lat_c, lon_c = centro
        distancia_centro = int(round(_distancia_metros(lat, lon, lat_c, lon_c)))

    resultado = {
        "categoria": categoria,
        "r300": conteo_300,
        "r500": conteo_500,
        "r1000": conteo_1000,
        "cercanos": cercanos,
        "distancia_centro_m": distancia_centro,
        "centro_referencia": centro_nombre,
        "fuente": "OpenStreetMap",
        "actualizado_en": datetime.now(timezone.utc).isoformat(),
    }
    negocio.competencia_json = json.dumps(resultado, ensure_ascii=False)
    negocio.competencia_actualizada_en = datetime.now(timezone.utc)
    return resultado
