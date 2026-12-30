"""Normalización de texto y teléfonos para detectar duplicados.

Ejemplo: "Barbería El Corte" y "barberia  el corte" producen la misma clave,
así que el sistema entiende que son el mismo negocio.
"""

import re
import unicodedata


def normalizar_texto(texto: str | None) -> str:
    """Pasa el texto a minúsculas, sin tildes y sin signos."""
    if not texto:
        return ""

    sin_tildes = "".join(
        caracter
        for caracter in unicodedata.normalize("NFKD", texto)
        if not unicodedata.combining(caracter)
    )
    limpio = re.sub(r"[^a-z0-9]+", " ", sin_tildes.lower())
    return re.sub(r"\s+", " ", limpio).strip()


def normalizar_telefono(telefono: str | None) -> str:
    """Deja solo los dígitos y quita el prefijo internacional.

    Acepta Uruguay (598) y Argentina (54), porque la base puede tener datos de
    ambos países. "+598 99 123 456" y "099 123 456" quedan como "99123456", de
    modo que se reconocen como el mismo número.
    """
    if not telefono:
        return ""

    digitos = re.sub(r"\D", "", telefono)

    for prefijo in ("598", "54"):
        if digitos.startswith(prefijo) and len(digitos) > 10:
            digitos = digitos[len(prefijo):]
            break

    if digitos.startswith("0") and len(digitos) >= 9:
        digitos = digitos[1:]

    return digitos


def numero_whatsapp(telefono: str | None, pais: str = "Uruguay") -> str:
    """Devuelve el número internacional solo con dígitos, listo para wa.me.

    Si el teléfono tiene varios números separados (por ejemplo con «;»), usa el
    primero. Si ya empieza con el prefijo de Uruguay (598) o Argentina (54), lo
    respeta; si es un número local, le agrega el prefijo del país configurado.
    """
    if not telefono:
        return ""

    partes = re.split(r"[;,\n/]| o ", telefono)
    elegido = next((parte for parte in partes if re.search(r"\d", parte)), telefono)
    digitos = re.sub(r"\D", "", elegido)
    if not digitos:
        return ""

    if digitos.startswith("598") and len(digitos) >= 11:
        return digitos
    if digitos.startswith("54") and len(digitos) >= 10:
        return digitos

    pais_limpio = (pais or "").strip().lower()
    if pais_limpio in ("argentina", "ar"):
        prefijo = "54"
    elif pais_limpio in ("uruguay", "uy", ""):
        prefijo = "598"
    else:
        prefijo = ""

    if digitos.startswith("0"):
        digitos = digitos[1:]

    if prefijo == "54":
        # Los celulares argentinos llevan un 9 después del 54.
        if not digitos.startswith("9"):
            return f"54{digitos}"
        return f"54{digitos}"

    return f"{prefijo}{digitos}"


def construir_texto_busqueda(
    nombre: str = "",
    direccion: str = "",
    ciudad: str = "",
    barrio: str = "",
    categoria: str = "",
    telefono: str = "",
    sitio_web: str = "",
    correo: str = "",
    extras: str = "",
) -> str:
    """Junta los datos en un texto sin tildes para que la búsqueda encuentre todo.

    Así, buscar "barberia" encuentra "Barbería El Corte".
    """
    partes = [
        nombre or "",
        direccion or "",
        ciudad or "",
        barrio or "",
        categoria or "",
        telefono or "",
        sitio_web or "",
        correo or "",
        extras or "",
    ]
    return normalizar_texto(" ".join(partes))


def construir_clave_unica(
    nombre: str,
    direccion: str = "",
    ciudad: str = "",
    telefono: str = "",
) -> str:
    """Crea una huella del negocio para no guardarlo dos veces.

    Usa el nombre y, como referencia, la dirección; si no hay dirección usa la
    ciudad y, si tampoco hay, el teléfono.
    """
    referencia = (
        normalizar_texto(direccion)
        or normalizar_texto(ciudad)
        or normalizar_telefono(telefono)
    )
    return f"{normalizar_texto(nombre)}|{referencia}"
