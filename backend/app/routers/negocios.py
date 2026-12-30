"""Endpoints del MÓDULO B: negocios."""

from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException, Query, Response, status
from sqlalchemy import and_, or_, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session, selectinload

from app.constantes import FUENTES_PRUEBA
from app.database import get_db
from app.models.negocio import Negocio
from app.schemas.negocio import (
    NegocioActualizar,
    NegocioCrear,
    NegocioSalida,
    RespuestaDatosGratis,
)
from app.services.auditoria_local import auditar_web_negocio
from app.services.datos_ejemplo import cargar_datos_ejemplo
from app.services.datos_gratis import (
    ErrorDatosGratis,
    actualizar_datos_gratis,
)
from app.services.zona import ErrorZona, analizar_zona_negocio
from app.services.exportacion_excel import generar_excel_negocios
from app.services.google_places import (
    ErrorGooglePlaces,
    actualizar_desde_google,
    obtener_foto_google,
)
from app.services.negocios import (
    aplicar_cambios,
    buscar_duplicado,
    crear_negocio,
    preparar_valores,
    recalcular_texto_busqueda,
)
from app.services.normalizacion import normalizar_texto

router = APIRouter(prefix="/api/negocios", tags=["negocios"])


def obtener_o_404(db: Session, negocio_id: int) -> Negocio:
    negocio = db.get(Negocio, negocio_id)
    if not negocio:
        raise HTTPException(
            status_code=404, detail=f"No existe un negocio con id {negocio_id}"
        )
    return negocio


# --- Rutas fijas (deben ir antes de /{negocio_id}) ---


@router.post("/datos-ejemplo", summary="Carga 5 negocios de prueba")
def cargar_ejemplos(db: Session = Depends(get_db)) -> dict:
    """Carga los negocios de ejemplo. Se puede ejecutar varias veces sin duplicar."""
    return cargar_datos_ejemplo(db)


@router.get(
    "/exportar.xlsx",
    summary="Descarga todos los negocios en un Excel",
    response_class=Response,
)
def exportar_excel(db: Session = Depends(get_db)) -> Response:
    """Genera un .xlsx con los negocios reales, los datos de prueba y un resumen."""
    negocios = list(
        db.scalars(
            select(Negocio)
            .options(selectinload(Negocio.prospecto))
            .order_by(Negocio.id)
        ).all()
    )
    contenido = generar_excel_negocios(negocios)
    nombre = f"negocios_{datetime.now().strftime('%Y%m%d_%H%M')}.xlsx"
    return Response(
        content=contenido,
        media_type=(
            "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
        ),
        headers={"Content-Disposition": f'attachment; filename="{nombre}"'},
    )


@router.get("", response_model=list[NegocioSalida], summary="Lista negocios con filtros")
def listar_negocios(
    q: str | None = Query(None, description="Busca en nombre, dirección o ciudad"),
    categoria: str | None = Query(None),
    ciudad: str | None = Query(None),
    potencial: str | None = Query(None),
    estado_analisis: str | None = Query(None),
    sin_web: bool | None = Query(None, description="Solo negocios sin página web"),
    sin_telefono: bool | None = Query(None, description="Solo negocios sin teléfono"),
    sin_correo: bool | None = Query(None, description="Solo negocios sin correo"),
    sin_redes: bool | None = Query(
        None, description="Solo negocios sin redes sociales"
    ),
    web_estado: str | None = Query(
        None, description="Estado de la auditoría web: ok, error o sin_web"
    ),
    sin_zona: bool | None = Query(
        None, description="Solo negocios sin análisis de competencia"
    ),
    incluir_prueba: bool = Query(
        True, description="Incluir negocios de ejemplo y simulación"
    ),
    limite: int = Query(100, ge=1, le=500),
    desplazamiento: int = Query(0, ge=0),
    db: Session = Depends(get_db),
) -> list[Negocio]:
    consulta = select(Negocio)

    if not incluir_prueba:
        consulta = consulta.where(~Negocio.fuente.in_(FUENTES_PRUEBA))
    if q:
        # Cada palabra debe aparecer, sin importar tildes ni mayúsculas.
        for palabra in normalizar_texto(q).split():
            consulta = consulta.where(Negocio.texto_busqueda.like(f"%{palabra}%"))
    if categoria:
        consulta = consulta.where(Negocio.categoria == categoria)
    if ciudad:
        consulta = consulta.where(Negocio.ciudad == ciudad)
    if potencial:
        consulta = consulta.where(Negocio.potencial == potencial)
    if estado_analisis:
        consulta = consulta.where(Negocio.estado_analisis == estado_analisis)
    if sin_web:
        consulta = consulta.where(
            or_(Negocio.sitio_web == "", Negocio.sitio_web.is_(None))
        )
    if sin_telefono:
        consulta = consulta.where(
            and_(
                or_(Negocio.telefono == "", Negocio.telefono.is_(None)),
                or_(
                    Negocio.telefono_google == "",
                    Negocio.telefono_google.is_(None),
                ),
                or_(Negocio.whatsapp_web == "", Negocio.whatsapp_web.is_(None)),
            )
        )
    if sin_correo:
        consulta = consulta.where(
            and_(
                or_(Negocio.correo == "", Negocio.correo.is_(None)),
                or_(Negocio.correo_google == "", Negocio.correo_google.is_(None)),
            )
        )
    if sin_redes:
        consulta = consulta.where(
            and_(
                or_(Negocio.instagram == "", Negocio.instagram.is_(None)),
                or_(Negocio.facebook == "", Negocio.facebook.is_(None)),
                or_(Negocio.redes_extra == "", Negocio.redes_extra.is_(None)),
            )
        )
    if web_estado:
        consulta = consulta.where(Negocio.web_estado == web_estado)
    if sin_zona:
        consulta = consulta.where(Negocio.competencia_actualizada_en.is_(None))

    consulta = (
        consulta.order_by(Negocio.creado_en.desc(), Negocio.id.desc())
        .limit(limite)
        .offset(desplazamiento)
    )
    return list(db.scalars(consulta).all())


@router.post(
    "",
    response_model=NegocioSalida,
    status_code=status.HTTP_201_CREATED,
    summary="Crea un negocio (rechaza duplicados)",
)
def crear(datos: NegocioCrear, db: Session = Depends(get_db)) -> Negocio:
    duplicado = buscar_duplicado(db, preparar_valores(datos))
    if duplicado:
        raise HTTPException(
            status_code=409,
            detail={
                "mensaje": "Ese negocio ya existe (duplicado evitado).",
                "negocio_id": duplicado.id,
                "nombre": duplicado.nombre,
            },
        )

    try:
        return crear_negocio(db, datos)
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail={"mensaje": "Ese negocio ya existe (conflicto al guardar)."},
        )


# --- Rutas con id ---


@router.get("/{negocio_id}", response_model=NegocioSalida, summary="Detalle de un negocio")
def detalle(negocio_id: int, db: Session = Depends(get_db)) -> Negocio:
    return obtener_o_404(db, negocio_id)


@router.patch("/{negocio_id}", response_model=NegocioSalida, summary="Edita un negocio")
def actualizar(
    negocio_id: int, datos: NegocioActualizar, db: Session = Depends(get_db)
) -> Negocio:
    negocio = obtener_o_404(db, negocio_id)
    aplicar_cambios(negocio, datos)

    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail={"mensaje": "Esos cambios chocan con otro negocio existente."},
        )

    db.refresh(negocio)
    return negocio


@router.delete(
    "/{negocio_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Elimina un negocio y su prospecto",
)
def eliminar(negocio_id: int, db: Session = Depends(get_db)) -> Response:
    negocio = obtener_o_404(db, negocio_id)
    db.delete(negocio)
    db.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.post(
    "/{negocio_id}/auditar-web",
    response_model=NegocioSalida,
    summary="Audita la web pública y extrae redes, WhatsApp y contacto",
)
def auditar_web(negocio_id: int, db: Session = Depends(get_db)) -> Negocio:
    negocio = obtener_o_404(db, negocio_id)
    auditar_web_negocio(negocio)
    recalcular_texto_busqueda(negocio)
    db.commit()
    db.refresh(negocio)
    return negocio


@router.post(
    "/{negocio_id}/analizar-zona",
    response_model=NegocioSalida,
    summary="Cuenta competidores cercanos con OpenStreetMap",
)
def analizar_zona(negocio_id: int, db: Session = Depends(get_db)) -> Negocio:
    negocio = obtener_o_404(db, negocio_id)
    try:
        analizar_zona_negocio(negocio)
    except ErrorZona as error:
        raise HTTPException(status_code=error.codigo, detail=error.mensaje)
    db.commit()
    db.refresh(negocio)
    return negocio


@router.post(
    "/{negocio_id}/datos-gratis",
    response_model=RespuestaDatosGratis,
    summary="Trae datos gratis de TomTom y/o Geoapify para la ficha",
)
def actualizar_datos_gratis_ficha(
    negocio_id: int, db: Session = Depends(get_db)
) -> RespuestaDatosGratis:
    """Sincroniza la ficha con TomTom y/o Geoapify según las claves."""
    negocio = obtener_o_404(db, negocio_id)
    try:
        proveedores, avisos = actualizar_datos_gratis(negocio)
    except ErrorDatosGratis as error:
        raise HTTPException(status_code=error.codigo, detail=error.mensaje)

    db.commit()
    db.refresh(negocio)
    return RespuestaDatosGratis(
        negocio=NegocioSalida.model_validate(negocio),
        proveedores=proveedores,
        avisos=avisos,
    )


@router.post(
    "/{negocio_id}/google-maps",
    response_model=NegocioSalida,
    summary="Trae datos oficiales de Google Places para la ficha",
)
def actualizar_google_maps(
    negocio_id: int, db: Session = Depends(get_db)
) -> Negocio:
    """Sincroniza la ficha con Google Places API (New). Requiere clave."""
    negocio = obtener_o_404(db, negocio_id)
    try:
        actualizar_desde_google(negocio)
    except ErrorGooglePlaces as error:
        raise HTTPException(status_code=error.codigo, detail=error.mensaje)

    db.commit()
    db.refresh(negocio)
    return negocio


@router.get(
    "/{negocio_id}/google-foto",
    summary="Devuelve la foto principal de Google Places sin exponer la clave",
)
def foto_google(negocio_id: int, db: Session = Depends(get_db)) -> Response:
    negocio = obtener_o_404(db, negocio_id)
    try:
        contenido, tipo = obtener_foto_google(negocio)
    except ErrorGooglePlaces as error:
        raise HTTPException(status_code=error.codigo, detail=error.mensaje)
    return Response(content=contenido, media_type=tipo)
