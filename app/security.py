from fastapi import Header, HTTPException, status
from app.config import settings


def validate_api_key(x_api_key: str | None = Header(default=None)):
    """
    Valida que el consumidor de la API envie una API Key interna.

    La API Key se recibe en el header:
    X-API-Key: valor_de_la_clave

    Esta es una medida simple y suficiente para una prueba tecnica local.
    En produccion podria reemplazarse por OAuth2, JWT o integracion con IAM.
    """
    if x_api_key != settings.internal_api_key:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="API Key invalida o no informada",
        )

    return True