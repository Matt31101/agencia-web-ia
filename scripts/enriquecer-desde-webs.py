"""Intenta completar correo, teléfono y resumen desde la web pública del local.

- Solo lee páginas públicas de la web oficial del negocio (no redes sociales ni
  agregadores como Facebook, Instagram o PedidosYa).
- No inventa datos: guarda solo correos/teléfonos encontrados en la web.
- Completa los campos externos si están vacíos (no pisa datos cargados).
- Hace una copia de seguridad de la base antes de escribir.

Ejecutar desde la raíz:
    .\\.venv\\Scripts\\python.exe scripts\\enriquecer-desde-webs.py
"""

from __future__ import annotations

import re
import sqlite3
import sys
import time
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import unquote, urljoin, urlparse

import httpx
from sqlalchemy import select

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ / "backend"))

from app.database import SessionLocal  # noqa: E402
from app.models.negocio import Negocio  # noqa: E402

DOMINIOS_IGNORADOS = (
    "facebook.com",
    "fb.com",
    "instagram.com",
    "pedidosya.",
    "tripadvisor.",
    "google.",
    "goo.gl",
    "wa.me",
    "whatsapp.",
    "youtube.com",
    "twitter.com",
    "x.com",
    "linkedin.com",
    "tiktok.com",
    "waze.com",
    "booking.com",
    "airbnb.",
)

EMAIL_RE = re.compile(
    r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}"
)
HREF_RE = re.compile(r"""href\s*=\s*["']([^"']+)["']""", re.I)
TEL_RE = re.compile(r"""href\s*=\s*["']tel:([^"']+)["']""", re.I)
META_DESC_RE = re.compile(
    r"""<meta[^>]+(?:name|property)\s*=\s*["'](?:description|og:description)["'][^>]+content\s*=\s*["']([^"']+)["']""",
    re.I,
)
META_DESC_ALT_RE = re.compile(
    r"""<meta[^>]+content\s*=\s*["']([^"']+)["'][^>]+(?:name|property)\s*=\s*["'](?:description|og:description)["']""",
    re.I,
)

PALABRAS_CONTACTO = (
    "contacto",
    "contact",
    "contactanos",
    "contáctanos",
    "nosotros",
    "quienes-somos",
    "quienes_somos",
    "empresa",
    "about",
)


def url_normalizada(url: str) -> str:
    url = (url or "").strip()
    if not url:
        return ""
    if not re.match(r"^https?://", url, re.I):
        url = "https://" + url
    return url


def url_permitida(url: str) -> bool:
    url = url_normalizada(url)
    if not url:
        return False
    host = (urlparse(url).hostname or "").lower()
    if not host:
        return False
    return not any(host == d or host.endswith("." + d) or d in host for d in DOMINIOS_IGNORADOS)


def limpiar_email(correo: str) -> str:
    correo = correo.strip().strip(".,;:()[]<>\"'").lower()
    if len(correo) > 200:
        return ""
    dominio = correo.split("@")[-1]
    if correo.endswith((".png", ".jpg", ".jpeg", ".gif", ".webp", ".svg", ".css", ".js")):
        return ""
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


def extraer_html(html: str, base_url: str) -> dict:
    emails = []
    for encontrado in EMAIL_RE.findall(html):
        limpio = limpiar_email(encontrado)
        if limpio and limpio not in emails:
            emails.append(limpio)

    telefonos = []
    for telefono in TEL_RE.findall(html):
        valor = unquote(telefono).strip()
        digitos = re.sub(r"\D", "", valor)
        if len(digitos) >= 7 and valor not in telefonos:
            telefonos.append(valor)

    descripcion = ""
    coincidencia = META_DESC_RE.search(html) or META_DESC_ALT_RE.search(html)
    if coincidencia:
        descripcion = re.sub(r"\s+", " ", coincidencia.group(1)).strip()[:600]

    host = (urlparse(base_url).hostname or "").lower()
    enlaces_contacto = []
    for href in HREF_RE.findall(html):
        href_limpio = href.strip()
        if not href_limpio or href_limpio.startswith(("#", "mailto:", "tel:", "javascript:")):
            continue
        url = urljoin(base_url, href_limpio)
        if (urlparse(url).hostname or "").lower() != host:
            continue
        if any(palabra in url.lower() for palabra in PALABRAS_CONTACTO):
            if url not in enlaces_contacto:
                enlaces_contacto.append(url)

    return {
        "emails": emails,
        "telefonos": telefonos,
        "descripcion": descripcion,
        "enlaces_contacto": enlaces_contacto[:2],
    }


def obtener_html(cliente: httpx.Client, url: str) -> str:
    try:
        respuesta = cliente.get(url)
    except httpx.HTTPError:
        return ""
    if respuesta.status_code >= 400:
        return ""
    tipo = (respuesta.headers.get("content-type") or "").lower()
    if "html" not in tipo and "text" not in tipo:
        return ""
    return respuesta.text[:500_000]


def hacer_backup() -> Path:
    db_path = RAIZ / "datos" / "agencia.db"
    backup = RAIZ / "datos" / f"agencia-backup-webs-{time.strftime('%Y%m%d-%H%M%S')}.db"
    origen = sqlite3.connect(db_path)
    destino = sqlite3.connect(backup)
    origen.backup(destino)
    destino.close()
    origen.close()
    return backup


def main() -> None:
    backup = hacer_backup()
    print("Backup:", backup.name)

    db = SessionLocal()
    negocios = list(db.scalars(select(Negocio).order_by(Negocio.id)).all())
    cabeceras = {
        "User-Agent": (
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
            "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124 Safari/537.36"
        )
    }
    revisados = 0
    emails_nuevos = 0
    telefonos_nuevos = 0
    resumenes_nuevos = 0

    with httpx.Client(
        timeout=12.0, follow_redirects=True, headers=cabeceras, verify=False
    ) as cliente:
        for negocio in negocios:
            web = negocio.sitio_web or negocio.sitio_web_google
            if not url_permitida(web):
                continue

            falta_email = not (negocio.correo or negocio.correo_google)
            falta_telefono = not (negocio.telefono or negocio.telefono_google)
            falta_resumen = not negocio.resumen_google
            if not (falta_email or falta_telefono or falta_resumen):
                continue

            revisados += 1
            base = url_normalizada(web)
            html = obtener_html(cliente, base)
            if not html:
                continue
            datos = extraer_html(html, base)

            if falta_email and not datos["emails"]:
                for enlace in datos["enlaces_contacto"]:
                    html2 = obtener_html(cliente, enlace)
                    if not html2:
                        continue
                    datos2 = extraer_html(html2, enlace)
                    datos["emails"].extend(
                        e for e in datos2["emails"] if e not in datos["emails"]
                    )
                    datos["telefonos"].extend(
                        t for t in datos2["telefonos"] if t not in datos["telefonos"]
                    )
                    if not datos["descripcion"] and datos2["descripcion"]:
                        datos["descripcion"] = datos2["descripcion"]
                    if datos["emails"]:
                        break

            cambios = False
            if falta_email and datos["emails"]:
                negocio.correo_google = datos["emails"][0]
                emails_nuevos += 1
                cambios = True
                print("  CORREO:", negocio.nombre, "->", negocio.correo_google)
            if falta_telefono and datos["telefonos"]:
                negocio.telefono_google = datos["telefonos"][0]
                telefonos_nuevos += 1
                cambios = True
                print("  TELEFONO:", negocio.nombre, "->", negocio.telefono_google)
            if falta_resumen and datos["descripcion"]:
                negocio.resumen_google = datos["descripcion"]
                resumenes_nuevos += 1
                cambios = True
            if cambios:
                negocio.actualizado_google_en = datetime.now(timezone.utc)
                db.commit()
            time.sleep(0.15)

    db.close()
    print(
        f"Webs revisadas: {revisados} | correos nuevos: {emails_nuevos} | "
        f"telefonos nuevos: {telefonos_nuevos} | resumenes nuevos: {resumenes_nuevos}"
    )


if __name__ == "__main__":
    main()
