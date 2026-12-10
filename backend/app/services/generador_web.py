"""Generador de páginas web de demostración (MÓDULO D).

Construye un HTML autocontenido a partir de los datos públicos del negocio y,
si existe, del último informe de IA. No usa JavaScript, imágenes externas ni
servicios de pago. Nada se publica: la página solo se previsualiza y descarga.
"""

from dataclasses import dataclass
from datetime import datetime
import html
import random
import re
from typing import TYPE_CHECKING
from urllib.parse import quote

from app.services.normalizacion import normalizar_texto

if TYPE_CHECKING:  # solo para que el editor entienda los tipos
    from app.models.analisis import Analisis
    from app.models.negocio import Negocio


@dataclass(frozen=True)
class PaginaGenerada:
    """Resultado listo para guardar en la tabla `paginas`."""

    titulo: str
    slug: str
    rubro: str
    html: str


@dataclass(frozen=True)
class Tema:
    """Textos y colores propios de cada rubro."""

    etiqueta: str
    acento: str
    acento_oscuro: str
    suave: str
    fuente_titulo: str
    titular: str
    descripcion: str
    servicios: tuple[tuple[str, str], ...]
    seccion_id: str
    seccion_nav: str


TEMAS: dict[str, Tema] = {
    "gastronomia": Tema(
        etiqueta="Gastronomía",
        acento="#c2410c",
        acento_oscuro="#7c2d12",
        suave="#fff7ed",
        fuente_titulo='Georgia, "Times New Roman", serif',
        titular="Cocina con identidad, en el corazón de {zona}",
        descripcion=(
            "{nombre} te espera en {zona}. Una propuesta pensada para disfrutar "
            "sin apuro, con atención cercana y el sabor de siempre."
        ),
        servicios=(
            ("Menú del día", "Opciones que acompañan cada momento del día."),
            ("Reservas", "Coordiná tu mesa de forma simple y rápida."),
            ("Eventos", "Cumpleaños, reuniones y encuentros especiales."),
        ),
        seccion_id="carta",
        seccion_nav="La carta",
    ),
    "inmobiliaria": Tema(
        etiqueta="Inmobiliaria",
        acento="#0f766e",
        acento_oscuro="#134e4a",
        suave="#f0fdfa",
        fuente_titulo='Georgia, "Times New Roman", serif',
        titular="Encontrá el espacio que estabas buscando",
        descripcion=(
            "Una propuesta visual para que {nombre} presente propiedades, "
            "servicios y formas de contacto en {zona}."
        ),
        servicios=(
            ("Compra y venta", "Espacio para mostrar inmuebles con información confirmada."),
            ("Alquileres", "Bloque preparado para propiedades disponibles."),
            ("Servicios", "Descripción a completar con la inmobiliaria."),
        ),
        seccion_id="propiedades",
        seccion_nav="Propiedades",
    ),
    "barberia": Tema(
        etiqueta="Barbería y estética",
        acento="#b45309",
        acento_oscuro="#1c1917",
        suave="#fffbeb",
        fuente_titulo='"Trebuchet MS", "Segoe UI", sans-serif',
        titular="Tu próximo corte, con tiempo para vos",
        descripcion=(
            "{nombre} te espera en {zona}. Cortes, barba y cuidado personal en "
            "un espacio pensado para que salgas como querés."
        ),
        servicios=(
            ("Corte", "Un corte a medida, con terminaciones prolijas."),
            ("Barba", "Perfilado y cuidado para mantener el estilo."),
            ("Color", "Cambios de tono y detalles personalizados."),
        ),
        seccion_id="turnos",
        seccion_nav="Turnos",
    ),
    "gimnasio": Tema(
        etiqueta="Gimnasio y fitness",
        acento="#4d7c0f",
        acento_oscuro="#1a2e05",
        suave="#f7fee7",
        fuente_titulo='"Trebuchet MS", "Segoe UI", sans-serif',
        titular="Entrená con un plan que se adapta a vos",
        descripcion=(
            "{nombre} abre sus puertas en {zona}. Espacio, equipo y "
            "acompañamiento para que entrenar sea parte de tu rutina."
        ),
        servicios=(
            ("Musculación", "Equipamiento y espacio para entrenar a tu ritmo."),
            ("Clases", "Propuestas grupales para sumar movimiento."),
            ("Asesoramiento", "Orientación para armar tu rutina."),
        ),
        seccion_id="planes",
        seccion_nav="Planes",
    ),
    "tienda": Tema(
        etiqueta="Tienda",
        acento="#7e22ce",
        acento_oscuro="#581c87",
        suave="#faf5ff",
        fuente_titulo='"Trebuchet MS", "Segoe UI", sans-serif',
        titular="Todo lo que buscás, en un solo lugar",
        descripcion=(
            "{nombre} te recibe en {zona}. Productos, atención personalizada y "
            "la comodidad de consultar por WhatsApp."
        ),
        servicios=(
            ("Catálogo", "Productos y categorías para encontrar lo que buscás."),
            ("Retiro en local", "Coordiná tu pedido y pasá a retirarlo."),
            ("Envíos", "Consultá las opciones disponibles para tu zona."),
        ),
        seccion_id="catalogo",
        seccion_nav="Catálogo",
    ),
    "servicios": Tema(
        etiqueta="Servicios",
        acento="#4338ca",
        acento_oscuro="#312e81",
        suave="#eef2ff",
        fuente_titulo='"Segoe UI", system-ui, sans-serif',
        titular="Soluciones claras, atención cercana",
        descripcion=(
            "{nombre} trabaja en {zona} con atención personalizada. Conocé los "
            "servicios y coordiná tu consulta."
        ),
        servicios=(
            ("Asesoría", "Acompañamiento para encontrar la mejor solución."),
            ("Atención personalizada", "Cada consulta se responde con cuidado."),
            ("Presupuestos", "Una propuesta clara antes de empezar."),
        ),
        seccion_id="proceso",
        seccion_nav="Cómo trabajamos",
    ),
}

# Cuatro composiciones y cuatro paletas sobrias. Las composiciones se rotan por
# negocio para que cada grupo de cuatro generaciones muestre todos los modelos.
DISENOS_DEMO = ("editorial", "centrado", "asimetrico", "panoramico")
PALETAS_DEMO: dict[str, dict[str, str]] = {
    "bosque": {
        "paper": "#0a0c0b", "soft": "#0f1311", "surface": "#121814",
        "footer": "#080a09", "ink": "#f1eee7", "muted": "#9ca096",
        "line": "rgba(241,238,231,.12)", "accent": "#a9c7b4",
        "accent_dark": "#263a2f", "accent_soft": "#c6ddcb", "brass": "#c9a86a",
    },
    "costa": {
        "paper": "#101820", "soft": "#0d151c", "surface": "#17232d",
        "footer": "#0a1118", "ink": "#edf1ee", "muted": "#a3adb1",
        "line": "rgba(237,241,238,.13)", "accent": "#9bc6c2",
        "accent_dark": "#173b3c", "accent_soft": "#c9dcd1", "brass": "#ddb981",
    },
    "arcilla": {
        "paper": "#1a1413", "soft": "#191211", "surface": "#241a18",
        "footer": "#110d0c", "ink": "#f2e9e3", "muted": "#b6a39d",
        "line": "rgba(242,233,227,.13)", "accent": "#d6a18d",
        "accent_dark": "#422823", "accent_soft": "#f1c4a8", "brass": "#e0b16c",
    },
    "oliva": {
        "paper": "#171912", "soft": "#15170f", "surface": "#22251a",
        "footer": "#10110c", "ink": "#eff0e7", "muted": "#aaae9a",
        "line": "rgba(239,240,231,.13)", "accent": "#c1c99a",
        "accent_dark": "#34402a", "accent_soft": "#d8e0b6", "brass": "#d3ad73",
    },
    "piedra": {
        "paper": "#f2efe8", "soft": "#e8e2d6", "surface": "#faf8f2",
        "footer": "#1b211c", "ink": "#282f2b", "muted": "#65706a",
        "line": "rgba(40,47,43,.14)", "accent": "#426757",
        "accent_dark": "#d5ddcf", "accent_soft": "#354b3e", "brass": "#a57240",
    },
}

_DISENO_EN_HTML = re.compile(
    r'<body\b[^>]*data-demo-layout="([a-z]+)"[^>]*data-demo-palette="([a-z]+)"',
    re.IGNORECASE,
)


def seleccionar_diseno(versiones_previas: list[str] | None = None) -> tuple[str, str]:
    """Elige al azar diseño y paleta evitando repeticiones recientes por negocio."""
    anteriores = []
    for html_previo in (versiones_previas or [])[:3]:
        coincidencia = _DISENO_EN_HTML.search(html_previo or "")
        if coincidencia:
            anteriores.append(coincidencia.groups())

    usados = {diseno for diseno, _ in anteriores}
    disponibles = [diseno for diseno in DISENOS_DEMO if diseno not in usados]
    if not disponibles:
        disponibles = list(DISENOS_DEMO)
    diseno = random.SystemRandom().choice(disponibles)

    paletas = list(PALETAS_DEMO)
    if anteriores and len(paletas) > 1:
        paletas = [paleta for paleta in paletas if paleta != anteriores[0][1]]
    return diseno, random.SystemRandom().choice(paletas)

# Palabras clave por rubro. Se comparan al inicio de cada palabra del texto
# normalizado, así "bar" no confunde con "abarrotes".
PALABRAS_RUBRO: tuple[tuple[str, tuple[str, ...]], ...] = (
    (
        "inmobiliaria",
        ("inmobiliaria", "bienes raices", "real estate", "propiedad", "alquiler", "corredor"),
    ),
    (
        "barberia",
        ("barber", "peluquer", "salon de belleza", "estetica", "belleza", "manicur", "spa"),
    ),
    (
        "gimnasio",
        ("gimnasio", "gym", "fitness", "crossfit", "yoga", "pilates", "entrenamiento", "deport"),
    ),
    (
        "tienda",
        (
            "tienda",
            "shop",
            "boutique",
            "almacen",
            "supermercado",
            "ferreteria",
            "libreria",
            "ropa",
            "zapateria",
            "joyeria",
            "floreria",
            "regaleria",
            "jugueteria",
            "pet shop",
            "veterinaria",
            "farmacia",
        ),
    ),
    (
        "gastronomia",
        (
            "restaurant",
            "cafeteria",
            "cafe",
            "bar",
            "pizz",
            "parrilla",
            "panader",
            "helader",
            "comida",
            "sushi",
            "birra",
            "cervecer",
            "rotiseria",
            "confiteria",
            "chiviter",
        ),
    ),
)


def detectar_rubro(categoria: str | None) -> str:
    """Devuelve la clave del rubro que mejor coincide con la categoría."""
    texto = normalizar_texto(categoria)
    if not texto:
        return "servicios"

    for rubro, palabras in PALABRAS_RUBRO:
        for palabra in palabras:
            if re.search(rf"(^|\s){re.escape(palabra)}", texto):
                return rubro
    return "servicios"


def _e(valor: object) -> str:
    """Escapa texto para usarlo dentro de HTML o de un atributo."""
    return html.escape(str(valor or ""), quote=True)


def _limpio(valor: object) -> str:
    return str(valor or "").strip()


def _numero_whatsapp(telefono: str | None) -> str:
    """Convierte un teléfono local uruguayo al formato internacional de WhatsApp."""
    digitos = re.sub(r"\D", "", telefono or "")
    if not digitos:
        return ""
    if digitos.startswith("598") and len(digitos) >= 11:
        return digitos
    if digitos.startswith("54") and len(digitos) >= 10:
        return digitos
    if digitos.startswith("0"):
        return "598" + digitos[1:]
    return "598" + digitos


def _url_mapa(negocio: "Negocio") -> str:
    """Enlace a OpenStreetMap: coordenadas si existen; si no, la dirección."""
    if negocio.latitud is not None and negocio.longitud is not None:
        return (
            "https://www.openstreetmap.org/"
            f"?mlat={negocio.latitud}&mlon={negocio.longitud}"
            f"#map=17/{negocio.latitud}/{negocio.longitud}"
        )

    direccion = ", ".join(
        parte
        for parte in (
            _limpio(negocio.direccion),
            _limpio(negocio.barrio),
            _limpio(negocio.ciudad),
        )
        if parte
    )
    if not direccion:
        return ""
    return "https://www.openstreetmap.org/search?query=" + quote(direccion)


def _slug(negocio: "Negocio") -> str:
    base = normalizar_texto(negocio.nombre).replace(" ", "-")[:60].strip("-")
    return f"{base}-{negocio.id}" if base else f"negocio-{negocio.id}"


def _titulo(negocio: "Negocio", tema: Tema) -> str:
    ciudad = _limpio(negocio.ciudad)
    if ciudad:
        return f"{_limpio(negocio.nombre) or 'Tu negocio'} | {tema.etiqueta} en {ciudad}"
    return f"{_limpio(negocio.nombre) or 'Tu negocio'} | {tema.etiqueta}"


def _tarjetas_servicios(tema: Tema) -> str:
    tarjetas = []
    for indice, (titulo, texto) in enumerate(tema.servicios, start=1):
        tarjetas.append(
            f'<article class="card">'
            f'<span class="card-icon" aria-hidden="true">{indice:02d}</span>'
            f"<h3>{_e(titulo)}</h3><p>{_e(texto)}</p>"
            f"</article>"
        )
    return "\n".join(tarjetas)


def _seccion_gastronomia() -> str:
    return """
<section class="section section-alt" id="carta">
  <div class="wrap">
    <div class="section-head">
      <p class="eyebrow">La carta</p>
      <h2>Un menú para cada momento</h2>
      <p>La estructura está lista para cargar las entradas, los platos principales y los postres reales del negocio.</p>
    </div>
    <div class="grid">
      <article class="card"><span class="card-icon">01</span><h3>Entradas</h3><p>Opciones para empezar y compartir. El contenido final lo define el negocio.</p></article>
      <article class="card"><span class="card-icon">02</span><h3>Platos principales</h3><p>El corazón de la carta, con espacio para las especialidades de la casa.</p></article>
      <article class="card"><span class="card-icon">03</span><h3>Postres</h3><p>Un cierre dulce para completar la experiencia.</p></article>
    </div>
    <p class="note">Contenido de ejemplo: no se inventaron platos, precios ni promociones.</p>
  </div>
</section>
"""


def _seccion_inmobiliaria() -> str:
    return """
<section class="section section-alt" id="propiedades">
  <div class="wrap">
    <div class="section-head">
      <p class="eyebrow">Catálogo</p>
      <h2>Propiedades para explorar</h2>
      <p>Una estructura visual para organizar venta, alquiler y fichas individuales cuando se cargue el inventario real.</p>
    </div>
    <div class="grid">
      <article class="card"><span class="card-icon">01</span><h3>Venta</h3><p>Espacio para fichas de inmuebles en venta.</p></article>
      <article class="card"><span class="card-icon">02</span><h3>Alquiler</h3><p>Espacio para propiedades en alquiler.</p></article>
      <article class="card"><span class="card-icon">03</span><h3>Ficha individual</h3><p>Fotos y características a completar con datos confirmados.</p></article>
    </div>
    <p class="note">Vista de ejemplo: no se muestran propiedades, fotos ni precios inventados.</p>
  </div>
</section>
"""


def _visual_demo(diseno: str, rubro: str) -> str:
    """Composición decorativa autocontenida, sin fotos o datos inventados."""
    etiqueta = _e(TEMAS[rubro].etiqueta)
    return """
<figure class="hero-art hero-art--{diseno}" aria-label="Composición abstracta de ejemplo">
  <div class="hero-art__canvas" aria-hidden="true">
    <span class="hero-art__shape hero-art__shape--main"></span>
    <span class="hero-art__shape hero-art__shape--side"></span>
    <span class="hero-art__shape hero-art__shape--detail"></span>
  </div>
  <figcaption class="hero-art__caption">
    <span class="hero-art__eyebrow">{etiqueta} · Diseño de muestra</span>
    <strong>Contenido visual de ejemplo</strong>
    <span>Se personaliza con información confirmada</span>
  </figcaption>
</figure>
""".format(diseno=diseno, etiqueta=etiqueta)


def _seccion_barberia() -> str:
    return """
<section class="section section-alt" id="turnos">
  <div class="wrap">
    <div class="section-head">
      <p class="eyebrow">Turnos</p>
      <h2>Reservar es simple</h2>
      <p>Un recorrido claro para que el cliente elija su servicio y confirme sin llamadas complicadas.</p>
    </div>
    <div class="grid">
      <article class="card"><span class="card-icon">01</span><h3>Elegí el servicio</h3><p>Corte, barba, color o el combo que prefieras.</p></article>
      <article class="card"><span class="card-icon">02</span><h3>Elegí día y hora</h3><p>Consultá los horarios disponibles y reservá tu lugar.</p></article>
      <article class="card"><span class="card-icon">03</span><h3>Confirmá por WhatsApp</h3><p>Recibí la confirmación y listo: te esperamos.</p></article>
    </div>
    <p class="note">La reserva online se conecta en la versión publicada. En esta vista previa se muestra la estructura.</p>
  </div>
</section>
"""


def _seccion_gimnasio() -> str:
    return """
<section class="section section-alt" id="planes">
  <div class="wrap">
    <div class="section-head">
      <p class="eyebrow">Planes</p>
      <h2>Elegí cómo entrenar</h2>
      <p>Los planes se adaptan a distintos objetivos y ritmos. Los valores finales los define el gimnasio.</p>
    </div>
    <div class="grid">
      <article class="card"><span class="card-icon">01</span><h3>Pase libre</h3><p>Acceso al salón para entrenar cuando te quede cómodo.</p><p class="price">Consultar</p></article>
      <article class="card"><span class="card-icon">02</span><h3>Plan mensual</h3><p>Rutina y seguimiento para sostener el entrenamiento.</p><p class="price">Consultar</p></article>
      <article class="card"><span class="card-icon">03</span><h3>Plan anual</h3><p>Todo el año de actividad con acompañamiento cercano.</p><p class="price">Consultar</p></article>
    </div>
    <p class="note">Contenido de ejemplo: los precios y horarios reales se cargan con el negocio.</p>
  </div>
</section>
"""


def _seccion_tienda() -> str:
    return """
<section class="section section-alt" id="catalogo">
  <div class="wrap">
    <div class="section-head">
      <p class="eyebrow">Catálogo</p>
      <h2>Productos y categorías</h2>
      <p>La página está preparada para organizar el catálogo y facilitar la consulta por WhatsApp.</p>
    </div>
    <div class="grid">
      <article class="card"><span class="card-icon">01</span><h3>Producto de ejemplo</h3><p>Espacio para la foto, el nombre y la descripción de cada artículo.</p></article>
      <article class="card"><span class="card-icon">02</span><h3>Categorías</h3><p>Una forma simple de ordenar todo lo que ofrece el local.</p></article>
      <article class="card"><span class="card-icon">03</span><h3>Pedidos y envíos</h3><p>El cliente consulta y coordina la entrega o el retiro.</p></article>
    </div>
    <p class="note">Contenido de ejemplo: las fotos, nombres y precios reales se cargan en la versión final.</p>
  </div>
</section>
"""


def _seccion_servicios() -> str:
    return """
<section class="section section-alt" id="proceso">
  <div class="wrap">
    <div class="section-head">
      <p class="eyebrow">Cómo trabajamos</p>
      <h2>Un proceso claro, de principio a fin</h2>
      <p>Sin vueltas: el cliente entiende qué necesita, recibe una propuesta y coordina el siguiente paso.</p>
    </div>
    <div class="grid">
      <article class="card"><span class="card-icon">01</span><h3>Nos contás qué necesitás</h3><p>Escuchamos el problema y las prioridades.</p></article>
      <article class="card"><span class="card-icon">02</span><h3>Recibís una propuesta</h3><p>Una solución clara, con alcance y tiempos.</p></article>
      <article class="card"><span class="card-icon">03</span><h3>Coordinamos la entrega</h3><p>Acompañamos el proceso hasta el resultado final.</p></article>
    </div>
  </div>
</section>
"""


SECCIONES = {
    "gastronomia": _seccion_gastronomia,
    "inmobiliaria": _seccion_inmobiliaria,
    "barberia": _seccion_barberia,
    "gimnasio": _seccion_gimnasio,
    "tienda": _seccion_tienda,
    "servicios": _seccion_servicios,
}


CSS = """
*,*::before,*::after{box-sizing:border-box}
html{scroll-behavior:smooth}
body{margin:0;background:var(--paper);color:var(--ink);font-family:"Segoe UI",system-ui,-apple-system,sans-serif;line-height:1.6}
a{color:inherit}
.wrap{width:min(1120px,100% - 2.5rem);margin-inline:auto}
.preview{position:sticky;top:0;z-index:60;display:flex;align-items:center;justify-content:center;gap:.6rem 1.2rem;flex-wrap:wrap;padding:.55rem 1rem;background:#0f172a;color:#cbd5e1;font-size:.72rem;text-align:center}
.preview strong{color:#fff;letter-spacing:.08em;text-transform:uppercase}
.preview-ia{color:#a5b4fc;border-left:1px solid #334155;padding-left:1rem}
.site-header{background:var(--paper);border-bottom:1px solid var(--line)}
.header-inner{display:flex;align-items:center;justify-content:space-between;gap:1rem;flex-wrap:wrap;padding-block:1rem}
.brand{display:flex;align-items:center;gap:.7rem;text-decoration:none;font-weight:700;letter-spacing:-.02em}
.brand-mark{display:grid;place-items:center;width:2.4rem;height:2.4rem;border-radius:.8rem;background:var(--accent);color:#fff;font-family:var(--font-title);font-size:1.1rem}
.nav{display:flex;gap:1rem;flex-wrap:wrap;font-size:.85rem}
.nav a{text-decoration:none;color:var(--muted)}
.nav a:hover,.nav a:focus-visible{color:var(--accent)}
.hero{position:relative;overflow:hidden;background:linear-gradient(135deg,var(--accent-dark),var(--accent));color:#fff;padding-block:clamp(3.5rem,9vw,7rem)}
.hero::after{content:"";position:absolute;right:-10rem;top:-12rem;width:34rem;height:34rem;border-radius:50%;background:radial-gradient(circle,rgba(255,255,255,.22),transparent 68%);pointer-events:none}
.hero .wrap{position:relative;z-index:1}
.eyebrow{margin:0;text-transform:uppercase;letter-spacing:.18em;font-size:.72rem;font-weight:700;color:var(--accent)}
.hero .eyebrow{color:var(--accent-soft)}
h1,h2,h3{font-family:var(--font-title)}
.hero h1{max-width:16ch;margin:.6rem 0 0;font-size:clamp(2.3rem,6vw,4.4rem);line-height:1.05;letter-spacing:-.03em}
.lead{max-width:58ch;margin:1.2rem 0 0;color:rgba(255,255,255,.84);font-size:clamp(1rem,2vw,1.15rem)}
.actions{display:flex;gap:.8rem;flex-wrap:wrap;margin-top:2rem}
.btn{display:inline-flex;align-items:center;justify-content:center;border-radius:999px;padding:.8rem 1.35rem;font-weight:650;font-size:.92rem;text-decoration:none;border:1px solid transparent;transition:transform .15s,background .15s}
.btn:hover{transform:translateY(-1px)}
.btn-primary{background:#fff;color:var(--accent-dark)}
.btn-ghost{border-color:rgba(255,255,255,.4);color:#fff}
.btn-ghost:hover{background:rgba(255,255,255,.12)}
.trust{display:flex;gap:1.2rem;flex-wrap:wrap;margin:2.2rem 0 0;padding:0;list-style:none;font-size:.8rem;color:rgba(255,255,255,.78)}
.trust li{display:flex;align-items:center;gap:.45rem}
.trust li::before{content:"";width:.4rem;height:.4rem;border-radius:50%;background:var(--accent-soft)}
.section{padding-block:clamp(3rem,7vw,5rem)}
.section-alt{background:var(--soft)}
.section-head{max-width:62ch;margin-bottom:2rem}
.section-head h2,.section h2{margin:.3rem 0 0;font-size:clamp(1.8rem,4vw,2.7rem);line-height:1.1;letter-spacing:-.02em}
.section-head p{margin:.8rem 0 0;color:var(--muted)}
.grid{display:grid;gap:1rem;grid-template-columns:repeat(auto-fit,minmax(220px,1fr))}
.card{background:#fff;border:1px solid var(--line);border-radius:1.2rem;padding:1.4rem;box-shadow:0 18px 50px -35px rgba(15,23,42,.35)}
.card-icon{display:inline-grid;place-items:center;width:2.2rem;height:2.2rem;border-radius:.7rem;background:var(--soft);color:var(--accent);font-weight:700;font-size:.8rem;font-family:"Segoe UI",system-ui,sans-serif}
.card h3{margin:.9rem 0 0;font-size:1.05rem}
.card p{margin:.35rem 0 0;color:var(--muted);font-size:.92rem}
.price{margin-top:.9rem;font-weight:700;color:var(--accent);font-size:.95rem}
.note{margin-top:1.4rem;font-size:.8rem;color:var(--muted);border-left:3px solid var(--accent);padding-left:.8rem}
.contact-grid{display:grid;gap:1rem;grid-template-columns:repeat(auto-fit,minmax(230px,1fr))}
.contact-card{background:#fff;border:1px solid var(--line);border-radius:1.2rem;padding:1.4rem}
.contact-card h3{margin:0;font-size:.72rem;text-transform:uppercase;letter-spacing:.15em;color:var(--accent);font-family:"Segoe UI",system-ui,sans-serif}
.contact-card p{margin:.55rem 0 0;color:var(--ink)}
.contact-card a{text-decoration:none;font-weight:600}
.contact-card a:hover{text-decoration:underline}
.hours{white-space:pre-line}
.btn-mini{display:inline-flex;margin-top:.7rem;border-radius:999px;background:var(--accent);color:#fff;padding:.45rem .9rem;font-size:.82rem;text-decoration:none}
.site-footer{background:#0f172a;color:#cbd5e1;padding-block:2rem;font-size:.8rem}
.site-footer .wrap{display:flex;justify-content:space-between;gap:1rem;flex-wrap:wrap}
.footer-brand{font-weight:700;color:#fff}
@media (max-width:640px){.preview{font-size:.66rem}.preview-ia{border-left:0;padding-left:0}.header-inner{align-items:flex-start}.nav{font-size:.8rem;gap:.75rem}.hero h1{max-width:100%}}
@media (prefers-reduced-motion:reduce){html{scroll-behavior:auto}.btn{transition:none}}

/* Paletas y modelos visuales aplicados a cualquier rubro. */
.demo-page{background:var(--paper);color:var(--ink)}
.demo-page .preview{background:var(--surface);color:var(--muted);border-bottom:1px solid var(--line)}
.demo-page .preview strong,.demo-page .eyebrow,.demo-page .preview-ia{color:var(--accent)}
.demo-page .preview-ia{border-color:var(--line)}
.demo-page .site-header,.demo-page .section-alt{background:var(--soft);border-color:var(--line)}
.demo-page .brand{font-family:var(--font-title);font-weight:500}
.demo-page .brand-mark{background:var(--surface);color:var(--accent);border:1px solid var(--line);border-radius:50%}
.demo-page .hero{background:linear-gradient(145deg,var(--paper),var(--soft));color:var(--ink)}
.demo-page .hero::after{background:radial-gradient(circle, color-mix(in srgb,var(--accent) 16%,transparent),transparent 68%)}
.demo-page .hero .lead{color:var(--muted)}
.demo-page .hero .btn-primary{background:var(--accent);color:var(--paper)}
.demo-page .hero .btn-ghost{border-color:var(--line);color:var(--ink)}
.demo-page .trust{color:var(--muted)}
.demo-page .trust li::before{background:var(--brass)}
.demo-page .card,.demo-page .contact-card{background:var(--surface);color:var(--ink);border:1px solid var(--line);border-radius:var(--card-radius,1rem);box-shadow:none}
.demo-page .card-icon{background:var(--soft);color:var(--brass);border:1px solid var(--line);border-radius:var(--icon-radius,.7rem)}
.demo-page .card p,.demo-page .section-head p{color:var(--muted)}
.demo-page .contact-card h3,.demo-page .btn-mini{color:var(--accent)}
.demo-page .btn-mini{background:var(--accent);color:var(--paper)}
.demo-page .site-footer{background:var(--footer);color:var(--muted);border-top:1px solid var(--line)}
.demo-page .footer-brand{color:var(--ink);font-family:var(--font-title);font-weight:500}
.rubro-inmobiliaria h1,.rubro-inmobiliaria h2,.rubro-inmobiliaria h3{font-family:Georgia,'Times New Roman',serif;font-weight:400}
.rubro-inmobiliaria .section{padding-block:clamp(4rem,8vw,7rem)}
.rubro-inmobiliaria .card h3{font-size:1.3rem}
.hero-art{position:relative;width:100%;max-width:600px;margin:0;padding:0 0 1.25rem 1.25rem}
.hero-art__canvas{position:relative;aspect-ratio:1.08;overflow:hidden;background:radial-gradient(ellipse at 72% 22%,color-mix(in srgb,var(--brass) 28%,transparent),transparent 32%),linear-gradient(145deg,var(--surface),var(--soft));border:1px solid var(--line)}
.hero-art__canvas::before{content:"";position:absolute;inset:0;background:linear-gradient(90deg,var(--line) 1px,transparent 1px),linear-gradient(var(--line) 1px,transparent 1px);background-size:clamp(32px,5vw,56px) clamp(32px,5vw,56px);mask-image:linear-gradient(to bottom,#000,transparent 90%)}
.hero-art__shape{position:absolute;display:block;border:1px solid color-mix(in srgb,var(--accent) 48%,transparent);background:linear-gradient(145deg,color-mix(in srgb,var(--accent) 20%,transparent),color-mix(in srgb,var(--accent) 4%,transparent))}
.hero-art__shape--main{inset:20% 14% 0 18%;clip-path:polygon(0 12%,74% 0,100% 16%,100% 100%,0 100%)}
.hero-art__shape--side{inset:35% 45% 0 36%;opacity:.72}
.hero-art__shape--detail{width:28%;height:28%;right:9%;top:12%;border-radius:50%;background:color-mix(in srgb,var(--brass) 26%,transparent);border:0}
.hero-art__caption{position:absolute;left:0;right:1.25rem;bottom:0;display:grid;gap:.24rem;padding:1rem 1.15rem;background:var(--surface);border:1px solid var(--line)}
.hero-art__eyebrow{color:var(--accent);font-size:.66rem;letter-spacing:.12em;text-transform:uppercase}
.hero-art__caption strong{font:400 1.18rem Georgia,'Times New Roman',serif;color:var(--ink)}
.hero-art__caption>span:last-child{font-size:.78rem;color:var(--muted)}

.demo-layout--editorial{--card-radius:0px;--icon-radius:50%}
.demo-layout--editorial h1,.demo-layout--editorial h2{font-family:Georgia,'Times New Roman',serif;font-weight:400;letter-spacing:-.035em}
.demo-layout--editorial .hero .wrap{display:grid;grid-template-columns:1.05fr .95fr;align-items:center;gap:clamp(2rem,6vw,5rem)}
.demo-layout--editorial .hero h1{max-width:12ch;font-size:clamp(3rem,6.5vw,5.4rem);line-height:.99}
.demo-layout--editorial .hero-art{margin-left:auto}
.demo-layout--centrado{--card-radius:1.2rem;--icon-radius:.7rem}
.demo-layout--centrado h1,.demo-layout--centrado h2{font-family:Georgia,'Times New Roman',serif;font-weight:400;letter-spacing:-.025em}
.demo-layout--centrado .hero .wrap{display:grid;grid-template-columns:1fr;justify-items:center;text-align:center;gap:2rem}
.demo-layout--centrado .hero-copy{max-width:800px}
.demo-layout--centrado .hero h1,.demo-layout--centrado .hero .lead{margin-inline:auto}
.demo-layout--centrado .actions,.demo-layout--centrado .trust{justify-content:center}
.demo-layout--centrado .hero-art{max-width:850px;padding:0}
.demo-layout--centrado .hero-art__canvas{aspect-ratio:2.5}
.demo-layout--asimetrico{--card-radius:.3rem;--icon-radius:50%}
.demo-layout--asimetrico h1,.demo-layout--asimetrico h2{font-family:'Segoe UI',system-ui,sans-serif;font-weight:650;letter-spacing:-.045em}
.demo-layout--asimetrico .hero .wrap{display:grid;grid-template-columns:.86fr 1.14fr;align-items:center;gap:clamp(2rem,5vw,4rem)}
.demo-layout--asimetrico .hero-art{grid-column:1;grid-row:1;max-width:unset;padding:0 1rem 1rem 0}
.demo-layout--asimetrico .hero-copy{grid-column:2;grid-row:1}
.demo-layout--asimetrico .hero-art__canvas{aspect-ratio:.95}
.demo-layout--asimetrico .section-head{max-width:unset;border-left:2px solid var(--brass);padding-left:1rem}
.demo-layout--panoramico{--card-radius:.5rem;--icon-radius:.5rem}
.demo-layout--panoramico h1,.demo-layout--panoramico h2{font-family:Georgia,'Times New Roman',serif;font-weight:400;letter-spacing:-.03em}
.demo-layout--panoramico .hero .wrap{display:grid;grid-template-columns:1fr;gap:2rem}
.demo-layout--panoramico .hero-copy{display:grid;grid-template-columns:1fr 1fr;column-gap:2rem;align-items:end}
.demo-layout--panoramico .hero-copy>.eyebrow,.demo-layout--panoramico .actions,.demo-layout--panoramico .trust{grid-column:1/-1}
.demo-layout--panoramico .hero h1{grid-column:1;grid-row:2;margin:0}
.demo-layout--panoramico .hero .lead{grid-column:2;grid-row:2;margin:0 0 .25rem}
.demo-layout--panoramico .hero-art{max-width:unset;padding:0}
.demo-layout--panoramico .hero-art__canvas{aspect-ratio:3.2}
.demo-layout--panoramico .section-head{max-width:unset;display:flex;align-items:end;justify-content:space-between;gap:2rem}
.demo-layout--panoramico .section-head p{max-width:44ch}
.demo-layout--panoramico .section .grid{grid-template-columns:repeat(3,minmax(0,1fr))}
.demo-layout--panoramico .section .grid>.card:first-child{grid-column:span 1}
@media(max-width:760px){.demo-page .hero .wrap,.demo-layout--editorial .hero .wrap,.demo-layout--asimetrico .hero .wrap{grid-template-columns:1fr;gap:2rem}.demo-layout--asimetrico .hero-art,.demo-layout--asimetrico .hero-copy{grid-column:1;grid-row:auto}.demo-layout--asimetrico .hero-art{order:2}.demo-layout--panoramico .hero-copy{display:block}.demo-layout--panoramico .hero .lead{margin-top:1rem}.demo-layout--panoramico .section-head{display:block}.demo-layout--panoramico .section .grid{grid-template-columns:1fr 1fr}}
@media(max-width:520px){.demo-page .hero h1{font-size:clamp(2.55rem,13vw,3.7rem)}.hero-art__canvas{aspect-ratio:1.05}.demo-layout--centrado .hero-art__canvas{aspect-ratio:1.35}.demo-layout--panoramico .hero-art__canvas{aspect-ratio:1.4}.demo-layout--panoramico .section .grid{grid-template-columns:1fr}.demo-layout--panoramico .section .grid>.card:first-child{grid-column:auto}}
"""

# Colores y tipografía que cambian según la paleta aleatoria elegida.
def _construir_css(tema: Tema, paleta_id: str) -> str:
    paleta = PALETAS_DEMO[paleta_id]
    variables = ":root{" + "".join(
        f"--{nombre}:{valor};" for nombre, valor in paleta.items()
    ) + f"--accent-soft:{paleta['accent_soft']};--font-title:{tema.fuente_titulo};}}"
    return variables + CSS


def _seccion_contacto(
    negocio: "Negocio", nombre: str, whatsapp: str
) -> tuple[str, bool]:
    bloques: list[str] = []

    direccion = ", ".join(
        parte
        for parte in (
            _limpio(negocio.direccion),
            _limpio(negocio.barrio),
            _limpio(negocio.ciudad),
        )
        if parte
    )
    mapa = _url_mapa(negocio)
    if direccion:
        enlace = (
            f'<a href="{_e(mapa)}" target="_blank" rel="noopener">'
            "Abrir en el mapa ↗</a>"
            if mapa
            else ""
        )
        bloques.append(
            f'<div class="contact-card"><h3>Ubicación</h3>'
            f"<p>{_e(direccion)}</p>{enlace}</div>"
        )

    telefono = _limpio(negocio.telefono)
    if telefono:
        digitos = re.sub(r"\D", "", telefono)
        bloques.append(
            f'<div class="contact-card"><h3>Teléfono</h3>'
            f'<p><a href="tel:+{digitos}">{_e(telefono)}</a></p></div>'
        )

    horarios = _limpio(negocio.horarios)
    if horarios:
        horarios_legibles = horarios.replace(", ", "\n")
        bloques.append(
            f'<div class="contact-card"><h3>Horarios</h3>'
            f'<p class="hours">{_e(horarios_legibles)}</p></div>'
        )

    if whatsapp:
        mensaje = quote(
            f"Hola {nombre}, vi su página web y quiero hacer una consulta.",
            safe="",
        )
        bloques.append(
            f'<div class="contact-card"><h3>WhatsApp</h3>'
            f'<p>La forma más rápida de resolver tu consulta.</p>'
            f'<a class="btn-mini" href="https://wa.me/{whatsapp}?text={mensaje}"'
            f' target="_blank" rel="noopener">Escribinos</a></div>'
        )

    if not bloques:
        return "", False

    return (
        '<section class="section" id="contacto"><div class="wrap">'
        '<div class="section-head"><p class="eyebrow">Contacto</p>'
        "<h2>Visitanos o escribinos</h2>"
        "<p>Estos son los datos públicos del negocio. Confirmá siempre horarios "
        "y disponibilidad antes de ir.</p></div>"
        f'<div class="contact-grid">{"".join(bloques)}</div>'
        "</div></section>",
        True,
    )


def generar_pagina(
    negocio: "Negocio",
    analisis: "Analisis | None" = None,
    versiones_previas: list[str] | None = None,
) -> PaginaGenerada:
    """Arma la página completa del negocio, con o sin informe de IA."""
    rubro = detectar_rubro(negocio.categoria)
    tema = TEMAS[rubro]

    nombre = _limpio(negocio.nombre) or "Tu negocio"
    zona = _limpio(negocio.barrio) or _limpio(negocio.ciudad) or "tu barrio"
    inicial = next((caracter for caracter in nombre if caracter.isalnum()), "N").upper()
    whatsapp = _numero_whatsapp(negocio.telefono)

    titular = tema.titular.format(zona=zona)
    descripcion = tema.descripcion.format(nombre=nombre, zona=zona)
    titulo = _titulo(negocio, tema)
    diseno, paleta = seleccionar_diseno(versiones_previas)

    seccion_contacto, tiene_contacto = _seccion_contacto(negocio, nombre, whatsapp)

    boton_whatsapp = ""
    if whatsapp:
        mensaje = quote(
            f"Hola {nombre}, vi su página web y quiero hacer una consulta.",
            safe="",
        )
        boton_whatsapp = (
            f'<a class="btn btn-primary" href="https://wa.me/{whatsapp}?text={mensaje}"'
            ' target="_blank" rel="noopener">Escribinos por WhatsApp</a>'
        )

    boton_contacto = (
        '<a class="btn btn-ghost" href="#contacto">Ver ubicación y horarios</a>'
        if tiene_contacto
        else ""
    )

    enlaces_nav = [
        ("inicio", "Inicio"),
        ("servicios", "Servicios"),
        (tema.seccion_id, tema.seccion_nav),
        ("nosotros", "Nosotros"),
    ]
    if tiene_contacto:
        enlaces_nav.append(("contacto", "Contacto"))
    navegacion = "".join(
        f'<a href="#{ancla}">{_e(texto)}</a>' for ancla, texto in enlaces_nav
    )

    if analisis is not None:
        niveles = {"alto": "alta", "medio": "media", "bajo": "baja"}
        nivel = niveles.get(analisis.nivel_oportunidad, analisis.nivel_oportunidad or "baja")
        aviso_ia = (
            '<span class="preview-ia">Informe IA: oportunidad '
            f"{_e(nivel)} · {int(analisis.puntaje or 0)}/100</span>"
        )
    else:
        aviso_ia = '<span class="preview-ia">Sin informe de IA: textos base del rubro</span>'

    confianza = (
        ["Venta y alquiler"]
        if rubro == "inmobiliaria"
        else ["Atención personalizada"]
    )
    if whatsapp:
        confianza.append("Consulta por WhatsApp")
    if zona != "tu barrio":
        confianza.append(zona)
    items_confianza = "".join(f"<li>{_e(item)}</li>" for item in confianza)

    descripcion_meta = (
        f"{nombre}: {tema.etiqueta.lower()} en {zona}. "
        "Servicios, ubicación y datos de contacto."
    )
    anio = datetime.now().year
    clase_rubro = f"rubro-{rubro} demo-page demo-layout--{diseno}"
    visual_demo = _visual_demo(diseno, rubro)
    servicios_intro = (
        "Un espacio para presentar los servicios confirmados por la inmobiliaria."
        if rubro == "inmobiliaria"
        else "Una atención cercana y opciones pensadas para cada necesidad."
    )

    return PaginaGenerada(
        titulo=titulo,
        slug=_slug(negocio),
        rubro=rubro,
        html=f"""<!doctype html>
<html lang="es">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{_e(titulo)}</title>
<meta name="description" content="{_e(descripcion_meta)}">
<meta name="robots" content="noindex, nofollow">
<style>{_construir_css(tema, paleta)}</style>
</head>
<body class="{clase_rubro}" data-demo-layout="{diseno}" data-demo-palette="{paleta}">
<div class="preview">
  <span><strong>Vista previa</strong> · No publicada · Contenido de ejemplo</span>
  {aviso_ia}
</div>
<header class="site-header">
  <div class="wrap header-inner">
    <a class="brand" href="#inicio">
      <span class="brand-mark" aria-hidden="true">{_e(inicial)}</span>
      <span>{_e(nombre)}</span>
    </a>
    <nav class="nav" aria-label="Secciones">{navegacion}</nav>
  </div>
</header>
<main>
  <section class="hero" id="inicio">
    <div class="wrap">
      <div class="hero-copy">
        <p class="eyebrow">{_e(tema.etiqueta)} · {_e(zona)}</p>
        <h1>{_e(titular)}</h1>
        <p class="lead">{_e(descripcion)}</p>
        <div class="actions">{boton_whatsapp}{boton_contacto}</div>
        <ul class="trust">{items_confianza}</ul>
      </div>
      {visual_demo}
    </div>
  </section>

  <section class="section" id="servicios">
    <div class="wrap">
      <div class="section-head">
        <p class="eyebrow">Servicios</p>
        <h2>Qué podés encontrar</h2>
        <p>{_e(servicios_intro)}</p>
      </div>
      <div class="grid">{_tarjetas_servicios(tema)}</div>
    </div>
  </section>

  {SECCIONES[rubro]()}

  <section class="section" id="nosotros">
    <div class="wrap">
      <div class="section-head">
        <p class="eyebrow">Quiénes somos</p>
        <h2>{_e(nombre)}</h2>
        <p>{_e(nombre)} atiende en {_e(zona)}. Esta página reúne sus servicios,
        su ubicación y sus datos de contacto para que puedas llegar más rápido.</p>
      </div>
    </div>
  </section>

  {seccion_contacto}
</main>
<footer class="site-footer">
  <div class="wrap">
    <span class="footer-brand">{_e(nombre)}</span>
    <span>Vista previa generada por Agencia Web IA · {anio} · No publicada</span>
  </div>
</footer>
</body>
</html>
""",
    )
