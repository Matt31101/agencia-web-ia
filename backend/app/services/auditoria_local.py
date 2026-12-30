"""Auditoría técnica de la web pública del local y extracción de contacto/redes.

Sin costo y sin claves: descarga solo el HTML inicial de la web oficial (máximo
800 KB), analiza datos objetivos y completa redes sociales, WhatsApp, correo,
teléfono y descripción si estaban vacíos. No ejecuta JavaScript y no raspa
Google Maps ni redes sociales.
"""

from __future__ import annotations

import json
import re
import time
from datetime import datetime, timezone
from urllib.parse import parse_qs, urljoin, urlparse

import httpx

from app.models.negocio import Negocio
from app.services.auditoria_web import (
    _LectorHTML,
    _detectar_ano,
    _limpiar,
    _normalizar_url,
)

TIMEOUT_SEGUNDOS = 12.0
MAX_BYTES = 800_000
USER_AGENT = "AgenciaWebIA/0.2 (auditoria local de presencia digital)"

_EMAIL_RE = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")
_WA_RE = re.compile(
    r"(?:wa\.me/|api\.whatsapp\.com/send\?phone=|whatsapp://send\?phone=)(\d{7,15})",
    re.I,
)
_REDES_EXTRA = (
    ("tiktok.com", "TikTok"),
    ("twitter.com", "Twitter/X"),
    ("x.com", "Twitter/X"),
    ("youtube.com", "YouTube"),
    ("linkedin.com", "LinkedIn"),
    ("pinterest.", "Pinterest"),
    ("threads.net", "Threads"),
)


def _ahora_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


def _limpiar_url_social(url: str) -> str:
    limpia = (url or "").strip().rstrip("/")
    return limpia[:300]


def _limpiar_email(correo: str) -> str:
    correo = correo.strip().strip(".,;:()[]<>\"'").lower()
    if len(correo) > 200 or correo.endswith(
        (".png", ".jpg", ".jpeg", ".gif", ".webp", ".svg", ".css", ".js")
    ):
        return ""
    dominio = correo.split("@")[-1]
    if any(
        malo in dominio
        for malo in (
            "sentry.",
            "wixpress.com",
            "example.",
            "domain.com",
            "email.com",
            "tudominio",
            "midominio",
        )
    ):
        return ""
    if correo.startswith(("tu@", "nombre@", "email@", "correo@", "usuario@")):
        return ""
    return correo


def _resolver_enlace(base: str, href: str) -> str:
    href = (href or "").strip()
    if not href or href.startswith(("#", "mailto:", "tel:", "javascript:", "data:")):
        return ""
    try:
        return urljoin(base, href)
    except ValueError:
        return ""


def _clasificar_enlace(url: str) -> str:
    bajo = url.lower()
    if any(m in bajo for m in ("wa.me/", "api.whatsapp.com", "whatsapp://")):
        return "WhatsApp"
    if any(
        m in bajo
        for m in ("reserv", "booking", "opentable", "thefork", "calendly")
    ):
        return "Reservas"
    if any(
        m in bajo
        for m in ("pedidosya", "rappi", "ubereats", "delivery", "domicilio")
    ):
        return "Pedidos/Delivery"
    if any(m in bajo for m in ("/menu", "menu.", "carta", "catalogo")):
        return "Menú/Carta"
    if any(
        m in bajo
        for m in (
            "shop",
            "tienda",
            "carrito",
            "checkout",
            "mercadolibre",
            "shopify",
            "woocommerce",
            "/productos",
        )
    ):
        return "Tienda"
    return ""


def _analizar_enlaces(enlaces: list[str], base_url: str) -> dict:
    instagram = ""
    facebook = ""
    extra: list[str] = []
    whatsapp = ""
    intereses: list[dict] = []
    vistos_interes: set[str] = set()

    for href in enlaces:
        url = _resolver_enlace(base_url, href)
        if not url:
            continue
        bajo = url.lower()
        host = (urlparse(url).hostname or "").lower()

        if not whatsapp:
            coincidencia = _WA_RE.search(url)
            if coincidencia:
                whatsapp = coincidencia.group(1)[:60]

        if host.endswith("instagram.com") and not any(
            x in bajo for x in ("/p/", "/reel", "/explore", "/accounts", "/stories")
        ):
            instagram = instagram or _limpiar_url_social(url)
        elif (host.endswith("facebook.com") or host.endswith("fb.com")) and not any(
            x in bajo for x in ("/sharer", "/share", "/dialog", "/login")
        ):
            facebook = facebook or _limpiar_url_social(url)
        else:
            for dominio, _nombre in _REDES_EXTRA:
                if dominio in host:
                    limpia = _limpiar_url_social(url)
                    if limpia not in extra:
                        extra.append(limpia)
                    break

        tipo = _clasificar_enlace(url)
        if tipo and url not in vistos_interes and len(intereses) < 8:
            vistos_interes.add(url)
            intereses.append({"tipo": tipo, "url": url[:300]})

    return {
        "instagram": instagram,
        "facebook": facebook,
        "redes_extra": extra,
        "whatsapp": whatsapp,
        "intereses": intereses,
    }


def _datos_error(negocio: Negocio, url: str, estado: str, error: str) -> dict:
    return {
        "estado": estado,
        "url": url,
        "error": error,
        "puntaje": 0,
        "observaciones": [error],
        "revisada_en": _ahora_iso(),
    }


def _guardar(negocio: Negocio, auditoria: dict, estado: str) -> None:
    negocio.web_estado = estado
    negocio.web_auditoria_json = json.dumps(auditoria, ensure_ascii=False)
    negocio.web_revisada_en = datetime.now(timezone.utc)


def auditar_web_negocio(negocio: Negocio) -> dict:
    """Revisa la web oficial y completa datos públicos si faltaban."""
    sitio = (negocio.sitio_web or negocio.sitio_web_google or "").strip()
    if not sitio:
        auditoria = _datos_error(
            negocio, "", "sin_web", "El negocio no tiene sitio web guardado."
        )
        auditoria["puntaje"] = 0
        _guardar(negocio, auditoria, "sin_web")
        return auditoria

    url = _normalizar_url(sitio)
    if not url:
        auditoria = _datos_error(
            negocio, sitio, "error", "La dirección web guardada no es válida."
        )
        _guardar(negocio, auditoria, "error")
        return auditoria

    inicio = time.perf_counter()
    estado_http = None
    url_final = url
    tipo = ""
    encabezado = ""
    html = b""
    try:
        with httpx.Client(
            follow_redirects=True,
            timeout=httpx.Timeout(TIMEOUT_SEGUNDOS, connect=6.0),
            headers={
                "User-Agent": USER_AGENT,
                "Accept-Language": "es-UY,es;q=0.9",
            },
            verify=False,
        ) as cliente:
            with cliente.stream("GET", url) as respuesta:
                estado_http = respuesta.status_code
                url_final = str(respuesta.url)
                tipo = respuesta.headers.get("content-type", "").lower()
                encabezado = respuesta.encoding or "utf-8"
                pedazos: list[bytes] = []
                total = 0
                for pedazo in respuesta.iter_bytes():
                    pedazos.append(pedazo)
                    total += len(pedazo)
                    if total >= MAX_BYTES:
                        break
                html = b"".join(pedazos)[:MAX_BYTES]
    except httpx.TimeoutException:
        auditoria = _datos_error(
            negocio,
            url,
            "error",
            "La web tardó más de 12 segundos en responder.",
        )
        _guardar(negocio, auditoria, "error")
        return auditoria
    except httpx.HTTPError as error:
        auditoria = _datos_error(
            negocio,
            url,
            "error",
            f"No se pudo abrir la web ({type(error).__name__}).",
        )
        _guardar(negocio, auditoria, "error")
        return auditoria

    tiempo_ms = int((time.perf_counter() - inicio) * 1000)
    if estado_http and estado_http >= 400:
        auditoria = _datos_error(
            negocio,
            url,
            "error",
            f"La web respondió con un error {estado_http}.",
        )
        auditoria["url_final"] = url_final
        auditoria["estado_http"] = estado_http
        auditoria["tiempo_ms"] = tiempo_ms
        _guardar(negocio, auditoria, "error")
        return auditoria

    lector = _LectorHTML()
    contenido_html = ""
    if html and ("html" in tipo or not tipo or "text" in tipo):
        contenido_html = html.decode(encabezado, errors="replace")
        try:
            lector.feed(contenido_html)
            lector.close()
        except Exception:
            pass

    texto_visible = _limpiar(" ".join(lector.texto))
    titulo = _limpiar(lector.titulo)[:200]
    descripcion = _limpiar(lector.descripcion)[:400]
    enlaces = _analizar_enlaces(lector.enlaces, url_final)
    ano = _detectar_ano(texto_visible)
    https = urlparse(url_final).scheme == "https"
    responsive = bool(lector.viewport)
    plataforma = _limpiar(lector.generador)[:80]

    # Correo y teléfono público desde la web (solo si faltaban).
    correo_encontrado = ""
    for candidato in _EMAIL_RE.findall(contenido_html):
        limpio = _limpiar_email(candidato)
        if limpio:
            correo_encontrado = limpio
            break
    telefono_encontrado = ""
    for href in lector.enlaces:
        if href.lower().startswith("tel:"):
            valor = href[4:].strip()
            if len(re.sub(r"\D", "", valor)) >= 7:
                telefono_encontrado = valor
                break

    if not (negocio.correo or negocio.correo_google) and correo_encontrado:
        negocio.correo_google = correo_encontrado
    if not (negocio.telefono or negocio.telefono_google) and telefono_encontrado:
        negocio.telefono_google = telefono_encontrado[:60]
    if enlaces["whatsapp"] and not negocio.whatsapp_web:
        negocio.whatsapp_web = enlaces["whatsapp"]
    if enlaces["instagram"]:
        negocio.instagram = enlaces["instagram"][:300]
    if enlaces["facebook"]:
        negocio.facebook = enlaces["facebook"][:300]
    if enlaces["redes_extra"]:
        actuales = [
            linea.strip()
            for linea in (negocio.redes_extra or "").splitlines()
            if linea.strip()
        ]
        for red in enlaces["redes_extra"]:
            if red not in actuales:
                actuales.append(red)
        negocio.redes_extra = "\n".join(actuales[:10])
    if descripcion and not negocio.resumen_google:
        negocio.resumen_google = descripcion

    # Puntaje y observaciones objetivas.
    puntos = 100
    observaciones: list[str] = []
    if https:
        observaciones.append("Usa HTTPS")
    else:
        puntos -= 15
        observaciones.append("No usa HTTPS")
    if responsive:
        observaciones.append("Se adapta a celulares")
    else:
        puntos -= 20
        observaciones.append("No se adapta a celulares")
    if tiempo_ms > 4000:
        puntos -= 10
        observaciones.append(f"Carga lenta ({tiempo_ms / 1000:.1f} s)")
    elif tiempo_ms > 2000:
        puntos -= 4
        observaciones.append(f"Carga aceptable ({tiempo_ms / 1000:.1f} s)")
    else:
        observaciones.append(f"Carga rápida ({max(tiempo_ms, 1) / 1000:.1f} s)")
    if titulo:
        observaciones.append("Tiene título para Google")
    else:
        puntos -= 10
        observaciones.append("Sin título para Google")
    if descripcion:
        observaciones.append("Tiene descripción para Google")
    else:
        puntos -= 8
        observaciones.append("Sin descripción para Google")
    if ano and ano < datetime.now().year - 2:
        puntos -= 8
        observaciones.append(f"Copyright {ano} (desactualizado)")
    if lector.formularios == 0:
        puntos -= 5
        observaciones.append("No se detectó formulario de contacto")
    else:
        observaciones.append("Tiene formulario de contacto")
    if enlaces["whatsapp"]:
        observaciones.append("Tiene WhatsApp en la web")
    if enlaces["instagram"]:
        observaciones.append("Tiene Instagram")
    if enlaces["facebook"]:
        observaciones.append("Tiene Facebook")
    if not (
        enlaces["whatsapp"]
        or enlaces["instagram"]
        or enlaces["facebook"]
        or enlaces["redes_extra"]
    ):
        puntos -= 5
        observaciones.append("No se detectaron redes sociales ni WhatsApp")
    if plataforma:
        observaciones.append(f"Plataforma detectada: {plataforma}")

    auditoria = {
        "estado": "ok",
        "url": url,
        "url_final": url_final,
        "estado_http": estado_http,
        "https": https,
        "responsive": responsive,
        "tiempo_ms": tiempo_ms,
        "titulo": titulo,
        "descripcion": descripcion,
        "plataforma": plataforma,
        "ultimo_ano": ano,
        "formularios": lector.formularios,
        "whatsapp": bool(enlaces["whatsapp"]),
        "whatsapp_numero": enlaces["whatsapp"],
        "instagram": enlaces["instagram"],
        "facebook": enlaces["facebook"],
        "redes": enlaces["redes_extra"],
        "enlaces": enlaces["intereses"],
        "puntaje": max(0, min(100, puntos)),
        "observaciones": observaciones,
        "revisada_en": _ahora_iso(),
    }
    _guardar(negocio, auditoria, "ok")
    return auditoria
