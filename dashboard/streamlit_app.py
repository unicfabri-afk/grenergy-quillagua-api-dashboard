import os
from datetime import date, timedelta

import pandas as pd
import plotly.express as px
import requests
import streamlit as st
from dotenv import load_dotenv


load_dotenv()

API_BASE_URL = os.getenv("API_BASE_URL", "http://127.0.0.1:8000")
INTERNAL_API_KEY = os.getenv("INTERNAL_API_KEY", "")


st.set_page_config(
    page_title="Grenergy Quillagua Dashboard",
    page_icon="⚡",
    layout="wide",
)


def api_get(endpoint: str, params: dict | None = None):
    """
    Consume la API REST propia desarrollada en FastAPI.
    Todos los llamados incluyen X-API-Key.
    """
    url = f"{API_BASE_URL}{endpoint}"

    headers = {
        "X-API-Key": INTERNAL_API_KEY,
    }

    response = requests.get(
        url,
        headers=headers,
        params=params,
        timeout=60,
    )

    try:
        data = response.json()
    except ValueError:
        data = {"detail": response.text}

    return response.status_code, data


def normalize_records(raw_data):
    """
    Convierte respuestas JSON del CEN a tabla cuando es posible.
    Soporta estructuras con:
    - raw_data.data
    - raw_data.content
    - listas directas
    """
    if isinstance(raw_data, dict):
        if isinstance(raw_data.get("data"), list):
            return pd.json_normalize(raw_data["data"])

        if isinstance(raw_data.get("content"), list):
            return pd.json_normalize(raw_data["content"])

        return pd.json_normalize(raw_data)

    if isinstance(raw_data, list):
        return pd.json_normalize(raw_data)

    return pd.DataFrame()


def find_text_columns(df: pd.DataFrame):
    """
    Detecta columnas de texto para búsquedas simples.
    """
    return [
        col for col in df.columns
        if df[col].dtype == "object"
    ]


def filter_quillagua_variable(df: pd.DataFrame, variable: str):
    """
    Intenta filtrar registros asociados a la variable FRONTERA______220.
    Si no encuentra coincidencias, devuelve el dataframe original.
    """
    if df.empty:
        return df

    text_cols = find_text_columns(df)

    if not text_cols:
        return df

    mask = pd.Series(False, index=df.index)

    for col in text_cols:
        mask = mask | df[col].astype(str).str.contains(variable, case=False, na=False)

    filtered = df[mask]

    if filtered.empty:
        return df

    return filtered


st.title("⚡ Grenergy Quillagua Dashboard")
st.caption(
    "Dashboard desarrollado por Fabricio Valenzuela para consumir la API REST propia de datos CEN."
)

st.markdown(
    """
    Este dashboard consume una API REST local desarrollada con FastAPI.
    La API actúa como capa intermedia entre la interfaz web y las APIs públicas del Coordinador Eléctrico Nacional.
    """
)

with st.sidebar:
    st.header("Parámetros")

    default_day = date.today() - timedelta(days=1)

    selected_date = st.date_input(
        "Fecha para Costo Marginal",
        value=default_day,
    )

    period = st.text_input(
        "Periodo para Medidas",
        value=f"{selected_date.year}-{selected_date.month:02d}-01",
        help=(
            "El endpoint de medidas del CEN exige el parámetro period. "
            "Se deja editable para probar formatos."
        ),
    )

    st.divider()

    st.write("API Base URL:")
    st.code(API_BASE_URL)

    st.button("Actualizar datos", type="primary")


st.subheader("1. Estado de la API")

status_code, health_data = api_get("/health")

col1, col2, col3 = st.columns(3)

with col1:
    st.metric("Estado HTTP", status_code)

with col2:
    st.metric("API", health_data.get("status", "sin respuesta"))

with col3:
    st.metric("Proyecto", health_data.get("project", "N/A"))

with st.expander("Ver respuesta /health"):
    st.json(health_data)


st.subheader("2. Costo Marginal Online")

start_date = selected_date.strftime("%Y-%m-%d")
end_date = selected_date.strftime("%Y-%m-%d")

cm_status, cm_data = api_get(
    "/api/v1/quillagua/costo-marginal",
    params={
        "start_date": start_date,
        "end_date": end_date,
        "page": 0,
    },
)

st.write(f"Estado HTTP: `{cm_status}`")

if cm_status == 200:
    raw_cm = cm_data.get("raw_data", {})
    cm_df = normalize_records(raw_cm)
    cm_df = filter_quillagua_variable(
        cm_df,
        cm_data.get("variable", "FRONTERA______220"),
    )

    if not cm_df.empty:
        st.dataframe(cm_df, use_container_width=True)

        numeric_cols = cm_df.select_dtypes(include="number").columns.tolist()

        if numeric_cols:
            preferred_cols = ["cmg_usd_mwh_", "cmg_clp_kwh_"]

            default_index = 0
            for preferred_col in preferred_cols:
                if preferred_col in numeric_cols:
                    default_index = numeric_cols.index(preferred_col)
                    break

            selected_numeric_col = st.selectbox(
                "Columna numérica para graficar Costo Marginal",
                numeric_cols,
                index=default_index,
                key="cm_numeric_col",
            )

            fig = px.line(
                cm_df,
                y=selected_numeric_col,
                title=f"Costo Marginal Online - {selected_numeric_col}",
                markers=True,
            )

            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("La respuesta no contiene columnas numéricas directas para graficar.")
    else:
        st.warning("No fue posible transformar la respuesta de Costo Marginal a tabla.")

    with st.expander("Ver JSON Costo Marginal"):
        st.json(cm_data)

else:
    st.error("No fue posible obtener Costo Marginal desde la API propia.")
    st.json(cm_data)


st.subheader("3. Canales de Medidas - Quillagua")

canales_status, canales_data = api_get("/api/v1/quillagua/canales")

st.write(f"Estado HTTP: `{canales_status}`")

if canales_status == 200:
    raw_canales = canales_data.get("raw_data", {})
    canales_df = normalize_records(raw_canales)

    if not canales_df.empty:
        st.dataframe(canales_df, use_container_width=True)

        st.success(
            "Canales identificados para Quillagua. "
            "Los canales 1 y 3 corresponden a Energia_Activa (kWh), según la respuesta del CEN."
        )
    else:
        st.warning("No fue posible transformar los canales a tabla.")

    with st.expander("Ver JSON Canales"):
        st.json(canales_data)

else:
    st.error("No fue posible obtener los canales desde la API propia.")
    st.json(canales_data)


st.subheader("4. Energía Activa - Intento de consulta al endpoint Measurement")

st.markdown(
    """
    La API del CEN para `measurement` exige el parámetro `period`.
    En las pruebas realizadas, el endpoint rechaza distintos formatos de fecha.
    Por transparencia, el dashboard muestra el resultado real devuelto por la API.
    """
)

energia_status, energia_data = api_get(
    "/api/v1/quillagua/energia-activa",
    params={
        "period": period,
    },
)

st.write(f"Estado HTTP: `{energia_status}`")

if energia_status == 200:
    st.success("Consulta de Energía Activa realizada correctamente.")

    channel_1 = energia_data.get("channels", {}).get("channel_1", {}).get("data", {})
    channel_3 = energia_data.get("channels", {}).get("channel_3", {}).get("data", {})

    col_a, col_b = st.columns(2)

    with col_a:
        st.markdown("### Channel 1 - Energia Activa")
        df_ch1 = normalize_records(channel_1)
        if not df_ch1.empty:
            st.dataframe(df_ch1, use_container_width=True)
        else:
            st.json(channel_1)

    with col_b:
        st.markdown("### Channel 3 - Energia Activa")
        df_ch3 = normalize_records(channel_3)
        if not df_ch3.empty:
            st.dataframe(df_ch3, use_container_width=True)
        else:
            st.json(channel_3)

    with st.expander("Ver JSON Energía Activa"):
        st.json(energia_data)

else:
    st.warning(
        "El endpoint de medidas del CEN respondió con error. "
        "Esto queda documentado como una limitación detectada en la integración externa."
    )
    st.json(energia_data)


st.divider()

st.markdown(
    """
    **Decisión técnica:** se implementó una API REST propia con FastAPI, protegida mediante `X-API-Key`,
    y un dashboard en Streamlit que consume exclusivamente esa API. Las credenciales se manejan mediante
    variables de entorno para evitar exponer claves en el código fuente.
    """
)