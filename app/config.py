import os
from dataclasses import dataclass
from dotenv import load_dotenv

# Carga las variables desde el archivo .env
load_dotenv()


def get_required_env(var_name: str) -> str:
    """
    Lee una variable de entorno obligatoria.
    Si no existe, detiene la ejecucion con un mensaje claro.
    """
    value = os.getenv(var_name)

    if not value:
        raise RuntimeError(f"Falta configurar la variable de entorno: {var_name}")

    return value


@dataclass(frozen=True)
class Settings:
    # Informacion general
    project_name: str
    project_author: str

    # API CEN - Costo Marginal
    cen_cm_api_key: str
    cen_cm_url: str
    cm_variable: str

    # API CEN - Medidas
    cen_medidas_api_key: str
    cen_medidas_url: str
    cen_channel_url: str
    measure_point_id: str

    # Seguridad API propia
    internal_api_key: str

    # Dashboard
    api_base_url: str


settings = Settings(
    project_name=os.getenv("PROJECT_NAME", "Grenergy Quillagua API"),
    project_author=os.getenv("PROJECT_AUTHOR", "Fabricio Valenzuela"),

    cen_cm_api_key=get_required_env("CEN_CM_API_KEY"),
    cen_cm_url=get_required_env("CEN_CM_URL"),
    cm_variable=get_required_env("CM_VARIABLE"),

    cen_medidas_api_key=get_required_env("CEN_MEDIDAS_API_KEY"),
    cen_medidas_url=get_required_env("CEN_MEDIDAS_URL"),
    cen_channel_url=get_required_env("CEN_CHANNEL_URL"),
    measure_point_id=get_required_env("MEASURE_POINT_ID"),

    internal_api_key=get_required_env("INTERNAL_API_KEY"),

    api_base_url=os.getenv("API_BASE_URL", "http://127.0.0.1:8000"),
)