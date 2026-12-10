"""Endpoints del MÓDULO D: páginas web de demostración."""

from fastapi import APIRouter, Depends, HTTPException, Response, status
from fastapi.responses import HTMLResponse
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.negocio import Negocio
from app.models.pagina import Pagina
from app.schemas.pagina import EstadoPaginas, PaginaSalida
from app.services.generador_web import generar_pagina

router = APIRouter(prefix="/api", tags=["páginas"])


def _negocio_o_404(db: Session, negocio_id: int) -> Negocio:
    negocio = db.get(Negocio, negocio_id)
    if not negocio:
        raise HTTPException(
            status_code=404, detail=f"No existe un negocio con id {negocio_id}"
        )
    return negocio


def _pagina_o_404(db: Session, pagina_id: int) -> Pagina:
    pagina = db.get(Pagina, pagina_id)
    if not pagina:
        raise HTTPException(
            status_code=404, detail=f"No existe una página con id {pagina_id}"
        )
    return pagina


def _salida(pagina: Pagina) -> PaginaSalida:
    """Agrega las direcciones que consume la interfaz."""
    return PaginaSalida(
        id=pagina.id,
        negocio_id=pagina.negocio_id,
        titulo=pagina.titulo,
        slug=pagina.slug,
        rubro=pagina.rubro,
        usa_analisis=pagina.usa_analisis,
        creado_en=pagina.creado_en,
        url_vista=f"/api/paginas/{pagina.id}/vista",
        url_descarga=f"/api/paginas/{pagina.id}/descargar",
    )


@router.get(
    "/paginas/estado",
    response_model=EstadoPaginas,
    summary="Cuántas páginas se generaron",
)
def estado_paginas(db: Session = Depends(get_db)) -> EstadoPaginas:
    total = db.scalar(select(func.count()).select_from(Pagina)) or 0
    return EstadoPaginas(total=total)


@router.get(
    "/negocios/{negocio_id}/paginas",
    response_model=list[PaginaSalida],
    summary="Historial de páginas de un negocio",
)
def listar_paginas(
    negocio_id: int, db: Session = Depends(get_db)
) -> list[PaginaSalida]:
    _negocio_o_404(db, negocio_id)
    paginas = db.scalars(
        select(Pagina)
        .where(Pagina.negocio_id == negocio_id)
        .order_by(Pagina.id.desc())
    ).all()
    return [_salida(pagina) for pagina in paginas]


@router.post(
    "/negocios/{negocio_id}/pagina",
    response_model=PaginaSalida,
    status_code=status.HTTP_201_CREATED,
    summary="Genera una página nueva a partir de los datos del negocio",
)
def generar(
    negocio_id: int, db: Session = Depends(get_db)
) -> PaginaSalida:
    negocio = _negocio_o_404(db, negocio_id)

    # El historial viene ordenado del más nuevo al más viejo.
    analisis = negocio.analisis[0] if negocio.analisis else None
    versiones_previas = db.scalars(
        select(Pagina.html)
        .where(Pagina.negocio_id == negocio.id)
        .order_by(Pagina.id.desc())
        .limit(3)
    ).all()
    generada = generar_pagina(negocio, analisis, list(versiones_previas))

    pagina = Pagina(
        negocio_id=negocio.id,
        titulo=generada.titulo,
        slug=generada.slug,
        rubro=generada.rubro,
        html=generada.html,
        usa_analisis=analisis is not None,
    )
    db.add(pagina)
    db.commit()
    db.refresh(pagina)

    return _salida(pagina)


@router.get(
    "/paginas/{pagina_id}/vista",
    response_class=HTMLResponse,
    summary="Muestra el HTML de la página",
)
def ver_pagina(pagina_id: int, db: Session = Depends(get_db)) -> HTMLResponse:
    pagina = _pagina_o_404(db, pagina_id)
    return HTMLResponse(
        content=pagina.html,
        headers={"X-Content-Type-Options": "nosniff"},
    )


@router.get(
    "/paginas/{pagina_id}/descargar",
    summary="Descarga el HTML de la página",
)
def descargar_pagina(pagina_id: int, db: Session = Depends(get_db)) -> Response:
    pagina = _pagina_o_404(db, pagina_id)
    nombre = f"{pagina.slug or 'pagina'}.html"

    return Response(
        content=pagina.html,
        media_type="text/html; charset=utf-8",
        headers={
            "Content-Disposition": f'attachment; filename="{nombre}"',
            "X-Content-Type-Options": "nosniff",
        },
    )
