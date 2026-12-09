"""Auditoría técnica de la web de un negocio, sin dependencias nuevas.

Descarga solo la portada (con límite de tamaño) y extrae datos objetivos:
HTTPS, adaptación a celulares, título, velocidad, WhatsApp, redes, medición de
visitas y antigüedad visible.

No ejecuta JavaScript: analiza el HTML que entrega el servidor, que es lo que
lee un buscador. Es una limitación conocida y el informe la explica.
"""

from __future__ import annotations

from datetime import datetime
from html.parser import HTMLParser
import re
import time
from urllib.parse import urlparse

import httpx

TIMEOUT_SEGUNDOS = 12.0
MAX_BYTES = 800_000
USER_AGENT = "AgenciaWebIA/0.1 (auditoria local de presencia digital)"

_PATRON_COPYRIGHT = re.compile(
    r"(?:©|copyright|todos los derechos reservados)(.{0,120})", re.IGNORECASE
)
_PATRON_ANO = re.compile(r"(20\d{2})")


def _limpiar(texto: str) -> str:
    return re.sub(r"\s+", " ", texto or "").strip()


class _LectorHTML(HTMLParser):
    """Recolecta los datos que interesan sin guardar el HTML completo."""

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.titulo = ""
        self.descripcion = ""
        self.viewport = False
        self.generador = ""
        self.idioma = ""
        self.open_graph = False
        self.favicon = False
        self.h1 = 0
        self.h2 = 0
        self.imagenes = 0
        self.imagenes_sin_alt = 0
        self.formularios = 0
        self.enlaces: list[str] = []
        self.scripts: list[str] = []
        self.texto: list[str] = []
        self._dentro_titulo = False
        self._dentro_script = False
        self._ignorar_texto = False
        self._script_actual: list[str] = []

    def handle_starttag(self, tag: str, attrs) -> None:
        atributos = {clave.lower(): (valor or "") for clave, valor in attrs}

        if tag == "html":
            self.idioma = atributos.get("lang", "")[:12]
        elif tag == "title":
            self._dentro_titulo = True
        elif tag == "meta":
            nombre = (
                atributos.get("name") or atributos.get("property") or ""
            ).lower()
            contenido = atributos.get("content", "")
            if nombre == "description":
                self.descripcion = _limpiar(contenido)[:300]
            elif nombre == "viewport" and "width=device-width" in contenido.lower():
                self.viewport = True
            elif nombre == "generator":
                self.generador = _limpiar(contenido)[:80]
            elif nombre.startswith("og:"):
                self.open_graph = True
        elif tag == "h1":
            self.h1 += 1
        elif tag == "h2":
            self.h2 += 1
        elif tag == "img":
            self.imagenes += 1
            if not atributos.get("alt", "").strip():
                self.imagenes_sin_alt += 1
        elif tag == "form":
            self.formularios += 1
        elif tag == "a":
            enlace = atributos.get("href", "").strip()
            if enlace and len(self.enlaces) < 300:
                self.enlaces.append(enlace)
        elif tag == "link":
            if "icon" in atributos.get("rel", "").lower():
                self.favicon = True
        elif tag == "script":
            self._dentro_script = True
            self._script_actual = []
            fuente = atributos.get("src", "")
            if fuente:
                self.scripts.append(fuente[:300])
        elif tag in ("style", "noscript"):
            self._ignorar_texto = True

    def handle_endtag(self, tag: str) -> None:
        if tag == "title":
            self._dentro_titulo = False
        elif tag == "script":
            if self._script_actual:
                self.scripts.append(" ".join(self._script_actual))
            self._dentro_script = False
            self._script_actual = []
        elif tag in ("style", "noscript"):
            self._ignorar_texto = False

    def handle_data(self, datos: str) -> None:
        if self._dentro_titulo:
            self.titulo += datos
        elif self._dentro_script:
            if sum(len(trozo) for trozo in self._script_actual) < 4000:
                self._script_actual.append(datos)
        elif not self._ignorar_texto:
            self.texto.append(datos)


def _normalizar_url(sitio: str) -> str:
    sitio = (sitio or "").strip()
    if not sitio:
        return ""
    if not re.match(r"^https?://", sitio, re.IGNORECASE):
        sitio = "https://" + sitio
    partes = urlparse(sitio)
    if partes.scheme not in ("http", "https") or not partes.netloc:
        return ""
    return sitio


def _detectar_ano(texto: str) -> int | None:
    """Devuelve el año más reciente que aparezca junto a un aviso de copyright."""
    anios: list[int] = []
    for coincidencia in _PATRON_COPYRIGHT.finditer(texto[:200_000]):
        anios.extend(int(anio) for anio in _PATRON_ANO.findall(coincidencia.group(1)))

    if not anios:
        return None

    actual = datetime.now().year
    validos = [anio for anio in anios if 2000 <= anio <= actual + 1]
    return max(validos) if validos else None


def _datos_vacios(tiene_web: bool, sitio: str) -> dict:
    return {
        "tiene_web": tiene_web,
        "url": sitio,
        "url_final": "",
        "https": False,
        "estado_http": None,
        "tiempo_ms": None,
        "tamano_kb": None,
        "redirigido": False,
        "titulo": "",
        "descripcion": "",
        "viewport": False,
        "idioma": "",
        "h1": 0,
        "h2": 0,
        "imagenes": 0,
        "imagenes_sin_alt": 0,
        "formularios": 0,
        "whatsapp": False,
        "instagram": False,
        "facebook": False,
        "analytics": False,
        "pixel": False,
        "open_graph": False,
        "favicon": False,
        "generador": "",
        "ultimo_ano": None,
        "texto_muestra": "",
        "error": "",
    }


async def auditar_sitio(sitio_web: str) -> dict:
    """Revisa la portada del negocio y devuelve un diccionario con los hallazgos."""
    sitio = (sitio_web or "").strip()
    datos = _datos_vacios(bool(sitio), sitio)

    if not sitio:
        return datos

    url = _normalizar_url(sitio)
    if not url:
        datos["error"] = "La dirección web guardada no es válida."
        return datos

    inicio = time.perf_counter()

    try:
        async with httpx.AsyncClient(
            follow_redirects=True,
            timeout=httpx.Timeout(TIMEOUT_SEGUNDOS, connect=6.0),
            headers={
                "User-Agent": USER_AGENT,
                "Accept-Language": "es-AR,es;q=0.9",
                "Accept-Encoding": "gzip, deflate",
            },
        ) as cliente:
            async with cliente.stream("GET", url) as respuesta:
                estado = respuesta.status_code
                url_final = str(respuesta.url)
                tipo = respuesta.headers.get("content-type", "").lower()
                codificacion = respuesta.encoding or "utf-8"

                pedazos: list[bytes] = []
                total = 0
                async for pedazo in respuesta.aiter_bytes():
                    pedazos.append(pedazo)
                    total += len(pedazo)
                    if total >= MAX_BYTES:
                        break

                contenido = b"".join(pedazos)[:MAX_BYTES]
    except httpx.TimeoutException:
        datos["error"] = "La web tardó más de 12 segundos en responder."
        return datos
    except httpx.HTTPError as error:
        datos["error"] = f"No se pudo abrir la web ({type(error).__name__})."
        return datos

    datos["estado_http"] = estado
    datos["url_final"] = url_final
    datos["tiempo_ms"] = int((time.perf_counter() - inicio) * 1000)
    datos["tamano_kb"] = max(1, round(len(contenido) / 1024))
    datos["https"] = urlparse(url_final).scheme == "https"
    datos["redirigido"] = url_final.rstrip("/") != url.rstrip("/")

    if estado >= 400:
        datos["error"] = f"La web respondió con un error {estado}."

    lector = _LectorHTML()
    if contenido and ("html" in tipo or not tipo):
        try:
            lector.feed(contenido.decode(codificacion, errors="replace"))
            lector.close()
        except Exception:  # HTML muy roto: seguimos con lo que haya
            datos["error"] = datos["error"] or "El HTML de la web no se pudo leer."

    texto = _limpiar(" ".join(lector.texto))
    enlaces = " ".join(lector.enlaces).lower()
    codigo = " ".join(lector.scripts).lower()

    datos.update(
        {
            "titulo": _limpiar(lector.titulo)[:200],
            "descripcion": lector.descripcion,
            "viewport": lector.viewport,
            "idioma": lector.idioma,
            "h1": lector.h1,
            "h2": lector.h2,
            "imagenes": lector.imagenes,
            "imagenes_sin_alt": lector.imagenes_sin_alt,
            "formularios": lector.formularios,
            "whatsapp": any(
                marca in enlaces
                for marca in ("wa.me", "api.whatsapp.com", "whatsapp://")
            ),
            "instagram": "instagram.com" in enlaces,
            "facebook": "facebook.com" in enlaces or "fb.com" in enlaces,
            "analytics": any(
                marca in codigo
                for marca in (
                    "googletagmanager",
                    "google-analytics",
                    "gtag(",
                    "analytics.js",
                    "plausible.io",
                    "matomo",
                )
            ),
            "pixel": any(
                marca in codigo
                for marca in ("connect.facebook.net", "fbq(", "facebook pixel")
            ),
            "open_graph": lector.open_graph,
            "favicon": lector.favicon,
            "generador": lector.generador,
            "ultimo_ano": _detectar_ano(texto),
            "texto_muestra": texto[:1200],
        }
    )

    return datos
