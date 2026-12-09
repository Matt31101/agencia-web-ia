"""Generador de páginas web de demostración (MÓDULO D).

Construye un HTML autocontenido a partir de los datos públicos del negocio y,
si existe, del último informe de IA. No usa JavaScript, imágenes externas ni
servicios de pago. Nada se publica: la página solo se previsualiza y descarga.
"""

from dataclasses import dataclass
from datetime import datetime
import html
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
            "{nombre} acompaña cada búsqueda en {zona}: venta, alquiler y "
            "asesoramiento con atención personalizada."
        ),
        servicios=(
            ("Venta", "Propiedades seleccionadas para cada proyecto de vida."),
            ("Alquiler", "Opciones para vivir o instalar tu actividad."),
            ("Tasaciones", "Una referencia clara para tomar decisiones."),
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
      <p class="eyebrow">Propiedades</p>
      <h2>Un lugar para cada proyecto</h2>
      <p>Este espacio está preparado para mostrar las propiedades destacadas, sus fotos y sus características.</p>
    </div>
    <div class="grid">
      <article class="card"><span class="card-icon">01</span><h3>Venta</h3><p>Casas, apartamentos y espacios comerciales para comprar.</p></article>
      <article class="card"><span class="card-icon">02</span><h3>Alquiler</h3><p>Opciones para vivir o instalar tu actividad con comodidad.</p></article>
      <article class="card"><span class="card-icon">03</span><h3>Inversión</h3><p>Alternativas para hacer crecer tu patrimonio con asesoramiento.</p></article>
    </div>
    <p class="note">Contenido de ejemplo: las propiedades y los precios reales se cargan en la versión final.</p>
  </div>
</section>
"""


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
"""

# Colores y tipografía que cambian según el rubro.
def _construir_css(tema: Tema) -> str:
    variables = (
        ":root{--ink:#0f172a;--muted:#475569;--line:#e2e8f0;"
        "--paper:#f8fafc;"
        f"--soft:{tema.suave};--accent:{tema.acento};"
        f"--accent-dark:{tema.acento_oscuro};"
        # El texto sobre el degradado siempre es blanco; este tono se usa para
        # el detalle del rubro en la portada.
        f"--accent-soft:{tema.suave};--font-title:{tema.fuente_titulo};}}"
    )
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
    negocio: "Negocio", analisis: "Analisis | None" = None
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

    confianza = ["Atención personalizada"]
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
<style>{_construir_css(tema)}</style>
</head>
<body>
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
      <p class="eyebrow">{_e(tema.etiqueta)} · {_e(zona)}</p>
      <h1>{_e(titular)}</h1>
      <p class="lead">{_e(descripcion)}</p>
      <div class="actions">{boton_whatsapp}{boton_contacto}</div>
      <ul class="trust">{items_confianza}</ul>
    </div>
  </section>

  <section class="section" id="servicios">
    <div class="wrap">
      <div class="section-head">
        <p class="eyebrow">Servicios</p>
        <h2>Qué podés encontrar</h2>
        <p>Una atención cercana y opciones pensadas para cada necesidad.</p>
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
