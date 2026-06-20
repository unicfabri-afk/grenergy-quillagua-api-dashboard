# Grenergy Quillagua API & Dashboard

Prueba técnica desarrollada por **Fabricio Valenzuela** para el proceso de selección del cargo **IT Specialist** en Grenergy.

## Objetivo

El objetivo es consumir datos públicos del Coordinador Eléctrico Nacional de Chile, exponerlos mediante una API REST propia y visualizarlos en un dashboard web.

La solución considera:

* API REST propia con FastAPI.
* Dashboard web con Streamlit.
* Consumo de APIs públicas del CEN.
* Seguridad simple mediante `X-API-Key`.
* Variables de entorno para proteger claves.
* Documentación para ejecución local.

La solución está preparada para ejecución local.

---

## Arquitectura

APIs públicas CEN
↓
FastAPI - API REST propia
↓
Streamlit Dashboard

El dashboard no consume directamente las APIs del CEN. Consume la API propia desarrollada en FastAPI.

---

## Estructura del proyecto

```text
grenergy-quillagua-api-dashboard/
│
├── app/
│   ├── __init__.py
│   ├── main.py
│   ├── config.py
│   ├── security.py
│   └── cen_client.py
│
├── dashboard/
│   └── streamlit_app.py
│
├── .env.example
├── .gitignore
├── requirements.txt
└── README.md
```

---

## Variables de entorno

Crear un archivo `.env` en la raíz del proyecto usando como base `.env.example`.

Ejemplo:

```env
CEN_CM_API_KEY=pegar_api_key_costo_marginal
CEN_CM_URL=https://sipub.api.coordinador.cl:443/costo-marginal-online/v4/findByDate
CM_VARIABLE=FRONTERA______220

CEN_MEDIDAS_API_KEY=pegar_api_key_medidas
CEN_MEDIDAS_URL=https://medidas.api.coordinador.cl:443/medidas-v2/measurement
CEN_CHANNEL_URL=https://medidas.api.coordinador.cl:443/medidas-v2/channel
MEASURE_POINT_ID=FRONTERA_220_J7-J8_QUI

INTERNAL_API_KEY=definir_clave_interna

API_BASE_URL=http://127.0.0.1:8000

PROJECT_NAME=Grenergy Quillagua API
PROJECT_AUTHOR=Fabricio Valenzuela
```

El archivo `.env` no debe subirse al repositorio.

---

## Instalación

Crear entorno virtual:

```powershell
python -m venv .venv
```

Activar entorno virtual en Windows:

```powershell
.venv\Scripts\Activate.ps1
```

Instalar dependencias:

```powershell
python -m pip install -r requirements.txt
```

---

## Ejecución local de la API

Ejecutar:

```powershell
python -m uvicorn app.main:app --reload
```

Una vez ejecutada localmente, la API queda disponible en:

```text
http://127.0.0.1:8000
```

Documentación automática de FastAPI:

```text
http://127.0.0.1:8000/docs
```

---

## Ejecución local del dashboard

En otra terminal, con el entorno virtual activado:

```powershell
python -m streamlit run dashboard\streamlit_app.py
```

Una vez ejecutado localmente, el dashboard queda disponible en:

```text
http://localhost:8501
```

---

## Nota sobre localhost

Las URLs `http://127.0.0.1:8000`, `http://127.0.0.1:8000/docs` y `http://localhost:8501` no son públicas.

Están disponibles únicamente en el equipo donde se ejecute el proyecto.

Para revisar la solución, se debe clonar el repositorio, configurar `.env`, instalar dependencias y ejecutar la API y el dashboard localmente.

---

## Endpoints principales

### Health check

```http
GET /health
```

### Prueba de seguridad

```http
GET /api/v1/secure-test
```

Requiere header:

```http
X-API-Key: valor_de_la_api_key_interna
```

### Costo Marginal Online

```http
GET /api/v1/quillagua/costo-marginal?start_date=YYYY-MM-DD&end_date=YYYY-MM-DD&page=0
```

### Canales de medidas Quillagua

```http
GET /api/v1/quillagua/canales
```

Resultado obtenido desde CEN:

| channelId | slug   | description              |
| --------: | ------ | ------------------------ |
|         1 | kWhD   | Energia_Activa (kWh)     |
|         2 | kVarhD | Energia_Reactiva (kVarh) |
|         3 | kWhR   | Energia_Activa (kWh)     |
|         4 | kVarhR | Energia_Reactiva (kVarh) |

### Medidas por canal

```http
GET /api/v1/quillagua/medidas/channel?period=YYYY-MM-DD&channel_id=1
```

### Energía Activa

```http
GET /api/v1/quillagua/energia-activa?period=YYYY-MM-DD
```

---

## Seguridad implementada

La API propia está protegida mediante una API Key interna enviada en el header:

```http
X-API-Key: valor_de_la_api_key_interna
```

La clave se almacena como variable de entorno:

```env
INTERNAL_API_KEY=definir_clave_interna
```

Este mecanismo fue elegido porque es simple, verificable y suficiente para una prueba técnica local. En un entorno productivo podría evolucionar a JWT, OAuth2 o integración con IAM.

---

## Observación técnica sobre el endpoint de Medidas

Se logró consultar correctamente el endpoint de canales del servicio de Medidas del CEN para el punto Quillagua.

El endpoint `measurement` exige un parámetro `period`. Durante las pruebas se probaron múltiples formatos de fecha, pero la API externa respondió con error de validación para ese parámetro.

Por transparencia técnica, la API propia captura y expone ese error de forma controlada, y el dashboard muestra la limitación detectada sin simular datos no reales.

---

## Dashboard

El dashboard muestra:

* Estado de la API.
* Datos de Costo Marginal Online.
* Gráfico de Costo Marginal en USD/MWh.
* Canales de medidas disponibles para Quillagua.
* Identificación de canales de Energía Activa.
* Resultado real del intento de consulta al endpoint `measurement`.

---

## Autor

Desarrollado por:

**Fabricio Valenzuela**

Prueba técnica para el cargo:

**IT Specialist - Grenergy**
