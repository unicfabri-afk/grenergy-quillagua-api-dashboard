import requests
from fastapi import HTTPException

from app.config import settings


def call_cen_api(url: str, api_key: str, params: dict):
    """
    Funcion generica para consultar APIs del Coordinador Electrico Nacional.
    """

    final_params = {
        **params,
        "user_key": api_key,
    }

    headers = {
        "Accept": "application/json",
        "X-API-Key": api_key,
    }

    try:
        response = requests.get(
            url,
            params=final_params,
            headers=headers,
            timeout=30,
        )

        response.raise_for_status()

        return {
            "url": response.url,
            "status_code": response.status_code,
            "data": response.json(),
        }

    except requests.exceptions.HTTPError as error:
        raise HTTPException(
            status_code=response.status_code,
            detail={
                "message": "Error HTTP al consultar API del CEN",
                "url": response.url,
                "status_code": response.status_code,
                "response_text": response.text[:1000],
            },
        ) from error

    except requests.exceptions.RequestException as error:
        raise HTTPException(
            status_code=500,
            detail={
                "message": "Error de conexion al consultar API del CEN",
                "error": str(error),
            },
        ) from error

    except ValueError as error:
        raise HTTPException(
            status_code=500,
            detail={
                "message": "La respuesta del CEN no es JSON valido",
                "error": str(error),
            },
        ) from error


def build_period_candidates(period: str) -> list[str]:
    """
    Genera formatos alternativos para el parametro period del endpoint de medidas.

    La API del CEN informa que el parametro es de tipo Date, pero puede rechazar
    algunos formatos ISO. Por eso se prueban alternativas frecuentes.
    """

    candidates = []

    def add(value: str):
        if value and value not in candidates:
            candidates.append(value)

    add(period)

    # Si viene como YYYY-MM-DD
    if len(period) == 10 and period[4] == "-" and period[7] == "-":
        yyyy = period[0:4]
        mm = period[5:7]
        dd = period[8:10]

        add(f"{yyyy}/{mm}/{dd}")
        add(f"{dd}-{mm}-{yyyy}")
        add(f"{dd}/{mm}/{yyyy}")
        add(f"{yyyy}{mm}{dd}")
        add(f"{yyyy}-{mm}")
        add(f"{yyyy}/{mm}")
        add(f"{yyyy}{mm}")
        add(f"{mm}-{yyyy}")
        add(f"{mm}/{yyyy}")
        add(f"{yyyy}-{mm}-{dd}T00:00:00")
        add(f"{yyyy}-{mm}-{dd}T00:00:00.000Z")

    # Si viene como YYYY-MM
    if len(period) == 7 and period[4] == "-":
        yyyy = period[0:4]
        mm = period[5:7]

        add(f"{yyyy}-{mm}-01")
        add(f"{yyyy}/{mm}/01")
        add(f"01-{mm}-{yyyy}")
        add(f"01/{mm}/{yyyy}")
        add(f"{yyyy}{mm}")
        add(f"{mm}-{yyyy}")
        add(f"{mm}/{yyyy}")

    return candidates


def get_costo_marginal_online(start_date: str, end_date: str, page: int = 0):
    """
    Consulta Costo Marginal Online para el rango de fechas indicado.
    """

    params = {
        "startDate": start_date,
        "endDate": end_date,
        "page": page,
    }

    result = call_cen_api(
        url=settings.cen_cm_url,
        api_key=settings.cen_cm_api_key,
        params=params,
    )

    return {
        "source": "CEN - Costo Marginal Online",
        "project": "Quillagua",
        "variable": settings.cm_variable,
        "request": {
            "start_date": start_date,
            "end_date": end_date,
            "page": page,
        },
        "cen_url": result["url"],
        "raw_data": result["data"],
    }


def get_canales_quillagua():
    """
    Consulta los canales disponibles para el punto de medida Quillagua.
    """

    params = {
        "measurePointId": settings.measure_point_id,
    }

    result = call_cen_api(
        url=settings.cen_channel_url,
        api_key=settings.cen_medidas_api_key,
        params=params,
    )

    return {
        "source": "CEN - Canales de Medidas",
        "project": "Quillagua",
        "measure_point_id": settings.measure_point_id,
        "cen_url": result["url"],
        "raw_data": result["data"],
    }


def get_medidas_quillagua_by_channel(period: str, channel_id: str):
    """
    Consulta medidas de Quillagua para un channelId especifico.

    El endpoint measurement del CEN exige:
    - measurePointId
    - channelId
    - period

    Como el formato exacto de period puede variar, se prueban formatos alternativos.
    """

    period_candidates = build_period_candidates(period)
    errors = []

    for candidate in period_candidates:
        params = {
            "measurePointId": settings.measure_point_id,
            "channelId": channel_id,
            "period": candidate,
        }

        try:
            result = call_cen_api(
                url=settings.cen_medidas_url,
                api_key=settings.cen_medidas_api_key,
                params=params,
            )

            return {
                "source": "CEN - Medidas",
                "project": "Quillagua",
                "measure_point_id": settings.measure_point_id,
                "channel_id": channel_id,
                "period_requested": period,
                "period_sent_to_cen": candidate,
                "cen_url": result["url"],
                "raw_data": result["data"],
            }

        except HTTPException as error:
            errors.append(
                {
                    "period_tested": candidate,
                    "error": error.detail,
                }
            )

    raise HTTPException(
        status_code=400,
        detail={
            "message": "No fue posible consultar medidas del CEN con los formatos de period probados",
            "period_requested": period,
            "period_candidates": period_candidates,
            "last_error": errors[-1] if errors else None,
        },
    )


def get_energia_activa_quillagua(period: str):
    """
    Consulta los dos canales de Energia Activa del punto Quillagua.

    Segun la respuesta del endpoint de canales:
    - channelId 1: Energia_Activa (kWh)
    - channelId 3: Energia_Activa (kWh)
    """

    canal_1 = get_medidas_quillagua_by_channel(period=period, channel_id="1")
    canal_3 = get_medidas_quillagua_by_channel(period=period, channel_id="3")

    return {
        "source": "CEN - Medidas Energia Activa",
        "project": "Quillagua",
        "measure_point_id": settings.measure_point_id,
        "period_requested": period,
        "channels": {
            "channel_1": {
                "description": "Energia_Activa (kWh)",
                "period_sent_to_cen": canal_1["period_sent_to_cen"],
                "data": canal_1["raw_data"],
            },
            "channel_3": {
                "description": "Energia_Activa (kWh)",
                "period_sent_to_cen": canal_3["period_sent_to_cen"],
                "data": canal_3["raw_data"],
            },
        },
    }