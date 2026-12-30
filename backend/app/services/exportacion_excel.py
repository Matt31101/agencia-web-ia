"""Exportación de negocios a Excel (.xlsx) con la librería estándar.

No necesita openpyxl ni internet: arma el archivo XML que Excel, LibreOffice
y Google Sheets saben abrir. Los negocios reales van en una hoja y los datos
de ejemplo/simulación en otra, para no mezclarlos con prospectos reales.
"""

from __future__ import annotations

import re
import zipfile
from dataclasses import dataclass
from datetime import datetime
from io import BytesIO
from pathlib import Path
from xml.sax.saxutils import escape

from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from app.config import DATA_DIR
from app.models.negocio import Negocio

FUENTES_PRUEBA = {"ejemplo", "simulacion"}

_RE_CONTROL = re.compile(r"[\x00-\x08\x0B\x0C\x0E-\x1F]")


@dataclass(frozen=True)
class _Columna:
    titulo: str
    clave: str
    ancho: int
    numerica: bool = False


COLUMNAS: list[_Columna] = [
    _Columna("ID", "id", 7, numerica=True),
    _Columna("Nombre", "nombre", 30),
    _Columna("Categoría", "categoria", 18),
    _Columna("Dirección", "direccion", 32),
    _Columna("Ciudad", "ciudad", 20),
    _Columna("Barrio", "barrio", 16),
    _Columna("Teléfono", "telefono", 20),
    _Columna("Correo electrónico", "correo", 30),
    _Columna("Sitio web", "sitio_web", 34),
    _Columna("Latitud", "latitud", 12, numerica=True),
    _Columna("Longitud", "longitud", 12, numerica=True),
    _Columna("Horarios", "horarios", 30),
    _Columna("Fuente", "fuente", 15),
    _Columna("Fuente ID", "fuente_id", 18),
    _Columna("Estado análisis", "estado_analisis", 15),
    _Columna("Potencial", "potencial", 12),
    _Columna("Notas", "notas", 45),
    _Columna("Fecha recopilación", "fecha_recopilacion", 18),
    _Columna("Estado del prospecto", "prospecto_estado", 18),
    _Columna("Precio propuesto (USD)", "precio_propuesto", 16, numerica=True),
    _Columna("Ingreso cobrado (USD)", "ingreso_registrado_usd", 16, numerica=True),
    _Columna("Próximo contacto", "proximo_contacto", 16),
    _Columna("Instagram", "instagram", 34),
    _Columna("Facebook", "facebook", 34),
    _Columna("Otras redes", "redes_extra", 34),
    _Columna("WhatsApp web", "whatsapp_web", 16),
    _Columna("Tipo de cocina", "tipo_cocina", 18),
    _Columna("Medios de pago", "medios_pago", 28),
    _Columna("Accesibilidad", "accesibilidad", 24),
    _Columna("Servicios", "servicios", 28),
    _Columna("Etiquetas", "etiquetas", 24),
    _Columna("Estado web", "web_estado", 12),
    _Columna("Puntaje web", "web_puntaje", 12, numerica=True),
    _Columna("Web HTTPS", "web_https", 10),
    _Columna("Web responsive", "web_responsive", 12),
    _Columna("Web título", "web_titulo", 30),
    _Columna("Competidores 300 m", "comp_300", 14, numerica=True),
    _Columna("Competidores 500 m", "comp_500", 14, numerica=True),
    _Columna("Competidores 1 km", "comp_1000", 14, numerica=True),
    _Columna("Distancia al centro (m)", "distancia_centro", 16, numerica=True),
    _Columna("Web revisada", "web_revisada_en", 18),
    _Columna("Zona actualizada", "competencia_actualizada_en", 18),
]


def _limpiar_texto(valor: object) -> str:
    """Quita caracteres que Excel/XML no permiten y limita el largo."""
    texto = "" if valor is None else str(valor)
    texto = _RE_CONTROL.sub("", texto)
    return texto[:32767]


def _letra_columna(indice: int) -> str:
    """0 -> A, 25 -> Z, 26 -> AA."""
    letras = ""
    indice += 1
    while indice:
        indice, resto = divmod(indice - 1, 26)
        letras = chr(65 + resto) + letras
    return letras


def _celda(ref: str, valor: object, estilo: int, numerica: bool = False) -> str:
    if valor is None or valor == "":
        return f'<c r="{ref}" s="{estilo}"/>'

    if numerica and isinstance(valor, (int, float)) and not isinstance(valor, bool):
        return f'<c r="{ref}" s="{estilo}"><v>{valor!r}</v></c>'

    texto = escape(_limpiar_texto(valor))
    return (
        f'<c r="{ref}" s="{estilo}" t="inlineStr">'
        f'<is><t xml:space="preserve">{texto}</t></is></c>'
    )


def _formatear_fecha(valor: datetime | None) -> str:
    if not valor:
        return ""
    return valor.strftime("%Y-%m-%d %H:%M")


def _si_no(valor: object) -> str:
    if valor is True:
        return "Sí"
    if valor is False:
        return "No"
    return ""


def _registro(negocio: Negocio) -> dict:
    prospecto = negocio.prospecto
    latitud = negocio.latitud if negocio.latitud is not None else negocio.latitud_google
    longitud = (
        negocio.longitud if negocio.longitud is not None else negocio.longitud_google
    )
    auditoria = negocio.web_auditoria
    competencia = negocio.competencia
    return {
        "id": negocio.id,
        "nombre": negocio.nombre,
        "categoria": negocio.categoria or negocio.categoria_google,
        "direccion": negocio.direccion or negocio.direccion_google,
        "ciudad": negocio.ciudad,
        "barrio": negocio.barrio,
        "telefono": negocio.telefono or negocio.telefono_google,
        "correo": getattr(negocio, "correo", "") or negocio.correo_google,
        "sitio_web": negocio.sitio_web or negocio.sitio_web_google,
        "latitud": latitud,
        "longitud": longitud,
        "horarios": negocio.horarios or negocio.horarios_google,
        "fuente": negocio.fuente,
        "fuente_id": negocio.fuente_id,
        "estado_analisis": negocio.estado_analisis,
        "potencial": negocio.potencial,
        "notas": negocio.notas,
        "fecha_recopilacion": _formatear_fecha(negocio.fecha_recopilacion),
        "prospecto_estado": prospecto.estado if prospecto else "",
        "precio_propuesto": prospecto.precio_propuesto if prospecto else None,
        "ingreso_registrado_usd": (
            prospecto.ingreso_registrado_usd if prospecto else None
        ),
        "proximo_contacto": (
            prospecto.proximo_contacto.isoformat()
            if prospecto and prospecto.proximo_contacto
            else ""
        ),
        "instagram": negocio.instagram,
        "facebook": negocio.facebook,
        "redes_extra": negocio.redes_extra,
        "whatsapp_web": getattr(negocio, "whatsapp_web", ""),
        "tipo_cocina": negocio.tipo_cocina,
        "medios_pago": negocio.medios_pago,
        "accesibilidad": negocio.accesibilidad,
        "servicios": negocio.servicios,
        "etiquetas": negocio.etiquetas,
        "web_estado": negocio.web_estado,
        "web_puntaje": auditoria.get("puntaje"),
        "web_https": _si_no(auditoria.get("https")),
        "web_responsive": _si_no(auditoria.get("responsive")),
        "web_titulo": auditoria.get("titulo", ""),
        "comp_300": competencia.get("r300"),
        "comp_500": competencia.get("r500"),
        "comp_1000": competencia.get("r1000"),
        "distancia_centro": competencia.get("distancia_centro_m"),
        "web_revisada_en": _formatear_fecha(negocio.web_revisada_en),
        "competencia_actualizada_en": _formatear_fecha(
            negocio.competencia_actualizada_en
        ),
    }


def _hoja_tabla(columnas: list[_Columna], filas: list[dict]) -> str:
    ultima_columna = _letra_columna(len(columnas) - 1)
    ultima_fila = len(filas) + 1
    dimension = f"A1:{ultima_columna}{ultima_fila}"

    cols_xml = "".join(
        f'<col min="{i}" max="{i}" width="{columna.ancho}" customWidth="1"/>'
        for i, columna in enumerate(columnas, start=1)
    )

    filas_xml: list[str] = []
    encabezado = "".join(
        _celda(f"{_letra_columna(i)}1", columna.titulo, 1)
        for i, columna in enumerate(columnas)
    )
    filas_xml.append(f'<row r="1" ht="24" customHeight="1">{encabezado}</row>')

    for numero, fila in enumerate(filas, start=2):
        celdas = "".join(
            _celda(
                f"{_letra_columna(i)}{numero}",
                fila.get(columna.clave),
                2,
                numerica=columna.numerica,
            )
            for i, columna in enumerate(columnas)
        )
        filas_xml.append(f'<row r="{numero}">{celdas}</row>')

    return (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<worksheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main">'
        f'<dimension ref="{dimension}"/>'
        "<sheetViews><sheetView workbookViewId=\"0\">"
        '<pane ySplit="1" topLeftCell="A2" activePane="bottomLeft" state="frozen"/>'
        '<selection pane="bottomLeft" activeCell="A2" sqref="A2"/>'
        "</sheetView></sheetViews>"
        '<sheetFormatPr defaultRowHeight="15"/>'
        f"<cols>{cols_xml}</cols>"
        f"<sheetData>{''.join(filas_xml)}</sheetData>"
        f'<autoFilter ref="{dimension}"/>'
        "</worksheet>"
    )


def _hoja_resumen(filas: list[tuple[str, object]]) -> str:
    ultima_fila = len(filas) + 1
    filas_xml = [
        '<row r="1" ht="24" customHeight="1">'
        + _celda("A1", "Dato", 1)
        + _celda("B1", "Valor", 1)
        + "</row>"
    ]
    for numero, (etiqueta, valor) in enumerate(filas, start=2):
        filas_xml.append(
            f'<row r="{numero}">'
            + _celda(f"A{numero}", etiqueta, 3)
            + _celda(f"B{numero}", valor, 2)
            + "</row>"
        )

    return (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<worksheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main">'
        f'<dimension ref="A1:B{ultima_fila}"/>'
        "<sheetViews><sheetView workbookViewId=\"0\">"
        '<pane ySplit="1" topLeftCell="A2" activePane="bottomLeft" state="frozen"/>'
        '<selection pane="bottomLeft" activeCell="A2" sqref="A2"/>'
        "</sheetView></sheetViews>"
        '<sheetFormatPr defaultRowHeight="15"/>'
        '<cols><col min="1" max="1" width="46" customWidth="1"/>'
        '<col min="2" max="2" width="95" customWidth="1"/></cols>'
        f"<sheetData>{''.join(filas_xml)}</sheetData>"
        "</worksheet>"
    )


def _contar(negocios: list[Negocio], campo: str) -> int:
    return sum(1 for negocio in negocios if getattr(negocio, campo, "") not in (None, ""))


def _contar_fuente(negocios: list[Negocio], fuente: str) -> int:
    return sum(1 for negocio in negocios if negocio.fuente == fuente)


def _estilos_xml() -> str:
    return (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<styleSheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main">'
        '<fonts count="3">'
        '<font><sz val="11"/><name val="Calibri"/><family val="2"/></font>'
        '<font><b/><sz val="11"/><color rgb="FFFFFFFF"/><name val="Calibri"/><family val="2"/></font>'
        '<font><b/><sz val="11"/><name val="Calibri"/><family val="2"/></font>'
        "</fonts>"
        '<fills count="3">'
        '<fill><patternFill patternType="none"/></fill>'
        '<fill><patternFill patternType="gray125"/></fill>'
        '<fill><patternFill patternType="solid"><fgColor rgb="FF312E81"/>'
        '<bgColor indexed="64"/></patternFill></fill>'
        "</fills>"
        '<borders count="2">'
        "<border><left/><right/><top/><bottom/><diagonal/></border>"
        '<border><left style="thin"><color rgb="FFCBD5E1"/></left>'
        '<right style="thin"><color rgb="FFCBD5E1"/></right>'
        '<top style="thin"><color rgb="FFCBD5E1"/></top>'
        '<bottom style="thin"><color rgb="FFCBD5E1"/></bottom><diagonal/></border>'
        "</borders>"
        '<cellStyleXfs count="1"><xf numFmtId="0" fontId="0" fillId="0" borderId="0"/></cellStyleXfs>'
        '<cellXfs count="4">'
        '<xf numFmtId="0" fontId="0" fillId="0" borderId="0" xfId="0"/>'
        '<xf numFmtId="0" fontId="1" fillId="2" borderId="1" xfId="0"'
        ' applyFont="1" applyFill="1" applyBorder="1" applyAlignment="1">'
        '<alignment horizontal="left" vertical="center" wrapText="1"/></xf>'
        '<xf numFmtId="0" fontId="0" fillId="0" borderId="1" xfId="0"'
        ' applyBorder="1" applyAlignment="1">'
        '<alignment vertical="top" wrapText="1"/></xf>'
        '<xf numFmtId="0" fontId="2" fillId="0" borderId="1" xfId="0"'
        ' applyFont="1" applyBorder="1" applyAlignment="1">'
        '<alignment vertical="top" wrapText="1"/></xf>'
        "</cellXfs>"
        '<cellStyles count="1"><cellStyle name="Normal" xfId="0" builtinId="0"/></cellStyles>'
        "</styleSheet>"
    )


def generar_excel_negocios(negocios: list[Negocio]) -> bytes:
    """Devuelve el contenido de un .xlsx con los negocios y un resumen."""
    reales = [n for n in negocios if (n.fuente or "") not in FUENTES_PRUEBA]
    prueba = [n for n in negocios if (n.fuente or "") in FUENTES_PRUEBA]

    filas_reales = [_registro(n) for n in reales]
    filas_prueba = [_registro(n) for n in prueba]

    ahora = datetime.now().astimezone().strftime("%Y-%m-%d %H:%M")
    resumen: list[tuple[str, object]] = [
        ("Generado", ahora),
        ("Total de negocios", len(negocios)),
        ("Negocios reales (hoja «Negocios»)", len(reales)),
        ("Datos de prueba (hoja «Datos de prueba»)", len(prueba)),
        ("Reales con teléfono", _contar(reales, "telefono")),
        ("Reales con correo electrónico", _contar(reales, "correo")),
        ("Reales con sitio web", _contar(reales, "sitio_web")),
        ("Reales sin sitio web", len(reales) - _contar(reales, "sitio_web")),
        ("Reales con dirección", _contar(reales, "direccion")),
        ("Reales con Instagram", _contar(reales, "instagram")),
        ("Reales con Facebook", _contar(reales, "facebook")),
        (
            "Reales con auditoría web",
            sum(
                1
                for n in reales
                if (n.web_estado or "") in ("ok", "error", "sin_web")
            ),
        ),
        (
            "Reales con zona analizada",
            sum(1 for n in reales if n.competencia_actualizada_en is not None),
        ),
        ("Fuente OpenStreetMap", _contar_fuente(reales, "openstreetmap")),
        ("Fuente manual", _contar_fuente(reales, "manual")),
        (
            "Origen de los datos",
            "OpenStreetMap (ODbL) y carga manual. No incluye Google Maps: "
            "requiere la API oficial de Google Places y su clave.",
        ),
        (
            "Sobre los datos de prueba",
            "La hoja «Datos de prueba» contiene ejemplos y simulaciones que NO "
            "son negocios reales; no usar para contactar.",
        ),
    ]

    hojas = [
        ("Negocios", _hoja_tabla(COLUMNAS, filas_reales)),
        ("Datos de prueba", _hoja_tabla(COLUMNAS, filas_prueba)),
        ("Resumen", _hoja_resumen(resumen)),
    ]

    tipos_hoja = (
        "application/vnd.openxmlformats-officedocument.spreadsheetml.worksheet+xml"
    )
    overrides = "".join(
        f'<Override PartName="/xl/worksheets/sheet{i}.xml" ContentType="{tipos_hoja}"/>'
        for i in range(1, len(hojas) + 1)
    )
    content_types = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
        '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
        '<Default Extension="xml" ContentType="application/xml"/>'
        '<Override PartName="/xl/workbook.xml" '
        'ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet.main+xml"/>'
        f"{overrides}"
        '<Override PartName="/xl/styles.xml" '
        'ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.styles+xml"/>'
        '<Override PartName="/docProps/core.xml" '
        'ContentType="application/vnd.openxmlformats-package.core-properties+xml"/>'
        '<Override PartName="/docProps/app.xml" '
        'ContentType="application/vnd.openxmlformats-officedocument.extended-properties+xml"/>'
        "</Types>"
    )

    rels_raiz = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
        '<Relationship Id="rId1" '
        'Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" '
        'Target="xl/workbook.xml"/>'
        '<Relationship Id="rId2" '
        'Type="http://schemas.openxmlformats.org/package/2006/relationships/metadata/core-properties" '
        'Target="docProps/core.xml"/>'
        '<Relationship Id="rId3" '
        'Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/extended-properties" '
        'Target="docProps/app.xml"/>'
        "</Relationships>"
    )

    hojas_xml = "".join(
        f'<sheet name="{escape(nombre)}" sheetId="{i}" r:id="rId{i}"/>'
        for i, (nombre, _) in enumerate(hojas, start=1)
    )
    libro = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<workbook xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main" '
        'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships">'
        f"<sheets>{hojas_xml}</sheets>"
        "</workbook>"
    )

    rels_libro = "".join(
        f'<Relationship Id="rId{i}" '
        'Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/worksheet" '
        f'Target="worksheets/sheet{i}.xml"/>'
        for i in range(1, len(hojas) + 1)
    ) + (
        f'<Relationship Id="rId{len(hojas) + 1}" '
        'Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/styles" '
        'Target="styles.xml"/>'
    )
    rels_libro = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
        f"{rels_libro}</Relationships>"
    )

    creado = datetime.now().astimezone().strftime("%Y-%m-%dT%H:%M:%SZ")
    core = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<cp:coreProperties '
        'xmlns:cp="http://schemas.openxmlformats.org/package/2006/metadata/core-properties" '
        'xmlns:dc="http://purl.org/dc/elements/1.1/" '
        'xmlns:dcterms="http://purl.org/dc/terms/" '
        'xmlns:dcmitype="http://purl.org/dc/dcmitype/" '
        'xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance">'
        "<dc:title>Agencia Web IA - Negocios</dc:title>"
        "<dc:creator>Agencia Web IA</dc:creator>"
        f'<dcterms:created xsi:type="dcterms:W3CDTF">{creado}</dcterms:created>'
        "</cp:coreProperties>"
    )

    app_xml = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<Properties xmlns="http://schemas.openxmlformats.org/officeDocument/2006/extended-properties">'
        "<Application>Agencia Web IA</Application>"
        "</Properties>"
    )

    salida = BytesIO()
    with zipfile.ZipFile(salida, "w", zipfile.ZIP_DEFLATED) as archivo:
        archivo.writestr("[Content_Types].xml", content_types)
        archivo.writestr("_rels/.rels", rels_raiz)
        archivo.writestr("docProps/core.xml", core)
        archivo.writestr("docProps/app.xml", app_xml)
        archivo.writestr("xl/workbook.xml", libro)
        archivo.writestr("xl/_rels/workbook.xml.rels", rels_libro)
        archivo.writestr("xl/styles.xml", _estilos_xml())
        for i, (_, xml_hoja) in enumerate(hojas, start=1):
            archivo.writestr(f"xl/worksheets/sheet{i}.xml", xml_hoja)

    return salida.getvalue()


def guardar_excel_negocios(db: Session, ruta: Path | None = None) -> Path:
    """Genera el Excel con todos los negocios y lo guarda en `datos/`."""
    negocios = list(
        db.scalars(
            select(Negocio)
            .options(selectinload(Negocio.prospecto))
            .order_by(Negocio.id)
        ).all()
    )
    destino = ruta or (DATA_DIR / "negocios.xlsx")
    destino.parent.mkdir(parents=True, exist_ok=True)
    destino.write_bytes(generar_excel_negocios(negocios))
    return destino
