from fastapi import Depends, FastAPI, Query

from app.cen_client import (
    get_canales_quillagua,
    get_costo_marginal_online,
    get_energia_activa_quillagua,
    get_medidas_quillagua_by_channel,
)
from app.config import settings
from app.security import validate_api_key


app = FastAPI(
    title=settings.project_name,
    description=(
        "API REST desarrollada por Fabricio Valenzuela para exponer datos "
        "del proyecto Quillagua desde APIs publicas del Coordinador Electrico Nacional."
    ),
    version="1.0.0",
)


@app.get("/")
def root():
    return {
        "message": "API Grenergy Quillagua funcionando",
        "author": settings.project_author,
        "docs": "/docs",
    }


@app.get("/health")
def health():
    return {
        "status": "ok",
        "project": settings.project_name,
    }


@app.get("/api/v1/secure-test", dependencies=[Depends(validate_api_key)])
def secure_test():
    return {
        "status": "ok",
        "message": "Acceso autorizado con API Key interna",
    }


@app.get("/api/v1/quillagua/costo-marginal", dependencies=[Depends(validate_api_key)])
def costo_marginal(
    start_date: str = Query(..., description="Fecha inicio en formato YYYY-MM-DD"),
    end_date: str = Query(..., description="Fecha termino en formato YYYY-MM-DD"),
    page: int = Query(0, description="Pagina de resultados CEN"),
):
    return get_costo_marginal_online(
        start_date=start_date,
        end_date=end_date,
        page=page,
    )


@app.get("/api/v1/quillagua/canales", dependencies=[Depends(validate_api_key)])
def canales():
    return get_canales_quillagua()


@app.get("/api/v1/quillagua/medidas/channel", dependencies=[Depends(validate_api_key)])
def medidas_por_channel(
    period: str = Query(..., description="Periodo en formato YYYY-MM-DD"),
    channel_id: str = Query(
        ...,
        description="ChannelId obtenido desde /api/v1/quillagua/canales",
    ),
):
    return get_medidas_quillagua_by_channel(
        period=period,
        channel_id=channel_id,
    )


@app.get("/api/v1/quillagua/energia-activa", dependencies=[Depends(validate_api_key)])
def energia_activa(
    period: str = Query(..., description="Periodo en formato YYYY-MM-DD"),
):
    return get_energia_activa_quillagua(period=period)