# house_pricing_api

API para generar en línea predicciones del precio de venta (`SalePrice`) de casas del dataset **House Prices - Advanced Regression Techniques** (Kaggle). Usa el modelo ganador del proyecto de investigación y desarrollo `proyecto_pd`.

> **Estado:** en desarrollo. Ya funciona la predicción de una casa (`POST /predict_one_row`) y de varias a la vez (`POST /predict_multiple_rows`). Ver [Endpoints](#endpoints).

## Contenido

1. [Requisitos](#requisitos)
2. [Estructura del repositorio](#estructura-del-repositorio)
3. [Instalación](#instalación)
4. [Modelo](#modelo)
5. [Ejecutar la API](#ejecutar-la-api)
6. [Endpoints](#endpoints)
7. [Pruebas y estilo de código](#pruebas-y-estilo-de-código)
8. [Flujo de trabajo con git](#flujo-de-trabajo-con-git)

## Requisitos

- **Python 3.11.** Las versiones de las librerías del modelo están fijadas para esa versión.
- **El archivo del modelo**, `pipeline_inferencia.joblib`, generado por `proyecto_pd`. Ver [Modelo](#modelo).
- **Git.**

## Estructura del repositorio

```
house_pricing_api/
├── app/
│   ├── main.py            # crea la app FastAPI y registra las rutas
│   ├── api/
│   │   └── routes/        # endpoints (saludo.py, prediccion.py)
│   ├── core/              # configuración (config.py)
│   ├── schemas/           # esquemas pydantic de entrada y salida
│   └── services/          # carga del modelo y generación de predicciones
├── models/                # pipeline_inferencia.joblib (no se versiona)
├── logs/                  # logs de la API (no se versionan)
├── tests/                 # pruebas con pytest
├── requirements.txt       # dependencias con versiones fijadas
├── pyproject.toml         # configuración de pytest y ruff
└── README.md
```

| Carpeta | Responsabilidad |
|---|---|
| `app/api/routes/` | Solo la capa HTTP: recibe la petición, llama al servicio y devuelve la respuesta. |
| `app/schemas/` | Valida y documenta la entrada y la salida con pydantic. Aparece en la documentación automática de FastAPI. |
| `app/services/` | Carga el modelo una sola vez y genera las predicciones. No depende de FastAPI. |
| `app/core/` | Configuración (rutas, nombre del modelo, rangos válidos) y logging. |

## Instalación

### 1. Clonar el repositorio

```
git clone https://github.com/dorotthyestrada/house_pricing_api.git
cd house_pricing_api
```

### 2. Crear un entorno con Python 3.11

Con **conda** (Anaconda Prompt):

```
conda create -n env_house_pricing_api python=3.11 -y
conda activate env_house_pricing_api
```

O con **venv** (PowerShell):

```
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
```

### 3. Instalar las dependencias

```
pip install -r requirements.txt
```

## Modelo

La API usa `models/pipeline_inferencia.joblib`, que contiene tres pasos:

1. **Selección de features** (`MatchVariables`): recibe las columnas crudas de `test.csv`, se queda con las **30 features** de `MODEL_FEATURES` (`proyecto_pd/pipeline_config.yaml`) y descarta el resto.
2. El pipeline de **ingeniería de características** de `proyecto_pd` (imputación, codificación, outliers, transformaciones y escalado).
3. El modelo **GradientBoosting** ganador del torneo, entrenado con train + validación (1460 casas). Su RMSE en validación fue de 26,577 USD.

Devuelve `SalePrice` en **dólares**.

El archivo **no se versiona en git**, así que hay que copiarlo después de clonar:

```
copy ..\proyecto_pd\models\pipeline_inferencia.joblib models\
```

Si no existe en `proyecto_pd`, se genera ejecutando en orden sus notebooks `2.0-de-ingenieria_caracteristicas`, `3.0-de-entrenamiento_modelos` y `4.0-de-inferencia`.

> **Importante:** un `.joblib` solo se carga de forma confiable con las mismas versiones con las que se entrenó. No cambies las versiones de `scikit-learn`, `feature-engine`, `pandas`, `numpy` ni `joblib` en `requirements.txt` sin reentrenar y volver a copiar el modelo.
>
> Además, cargar un `.joblib` ejecuta código: usa solo modelos generados por el propio proyecto.

Para comprobar que el modelo carga correctamente:

```
python -c "import joblib; m = joblib.load('models/pipeline_inferencia.joblib'); print([n for n, _ in m.steps])"
```

Debe imprimir `['seleccionar_features', 'features', 'modelo']`.

## Ejecutar la API

Desde la raíz del repositorio, con el entorno activado:

```
uvicorn app.main:app --reload
```

> **Windows:** si PowerShell no reconoce `conda`, usa **Anaconda Prompt** para activar el entorno, o llama directamente al Python del entorno:
> `C:\Users\<usuario>\anaconda3\envs\env_house_pricing\python.exe -m uvicorn app.main:app --reload`

- **API:** http://127.0.0.1:8000
- **Documentación interactiva (Swagger):** http://127.0.0.1:8000/docs
- **Documentación alternativa (ReDoc):** http://127.0.0.1:8000/redoc

`--reload` reinicia el servidor al guardar cambios. Úsalo solo en desarrollo.

## Endpoints

| Método | Ruta | Descripción |
|---|---|---|
| `POST` | `/predict_one_row` | Predice `SalePrice` de una casa a partir de todas sus columnas |
| `POST` | `/predict_multiple_rows` | Predice `SalePrice` de varias casas (de 1 a 1000) en una sola solicitud |
| `POST` | `/saludar` | Ejemplo: devuelve un saludo con fecha y hora |

### `POST /predict_one_row`

**Entrada:** un objeto JSON con las **80 columnas de `test.csv`** (incluido `Id`), con los mismos nombres (por ejemplo, `1stFlrSF`).

- Todas las claves son obligatorias; si falta alguna, la API responde **422** indicando cuál.
- Los valores pueden ser `null`: el pipeline imputa los faltantes.
- El modelo solo usa 30 de las columnas; el pipeline descarta el resto.
- En `/docs` el cuerpo viene prellenado con una casa de ejemplo (`Id` 1461 de `test.csv`).

```json
{
    "Id": 1461,
    "MSSubClass": 20,
    "MSZoning": "RH",
    "LotFrontage": 80.0,
    "...": "...",
    "SaleType": "WD",
    "SaleCondition": "Normal"
}
```

**Salida:** un identificador único de la predicción (`uuid`, UUID4 nuevo en cada solicitud), el precio en dólares (`SalePrice`) y la fecha y hora en que se solicitó (`timestamp`).

```json
{
    "uuid": "3f2b8c1e-7a4d-4e9b-9c2a-1d5e6f7a8b9c",
    "SalePrice": 121938.22,
    "timestamp": "2026-11-26 20:07:38"
}
```

### `POST /predict_multiple_rows`

**Entrada:** un **arreglo JSON** de casas, directamente en el body (sin una clave que lo envuelva). Cada casa tiene el mismo formato que en `/predict_one_row`.

```json
[
    {"Id": 1461, "MSSubClass": 20, "MSZoning": "RH", "...": "...", "SaleCondition": "Normal"},
    {"Id": 1462, "MSSubClass": 20, "MSZoning": "RL", "...": "...", "SaleCondition": "Normal"}
]
```

Validaciones de entrada (responden **422** e indican la casa y el campo con problema, por ejemplo `["body", 1, "GrLivArea"]`):

- Se aceptan **de 1 a 1000 casas** por solicitud; una lista vacía o con más de 1000 casas se rechaza.
- El body debe ser un arreglo: un objeto (por ejemplo `{"casas": [...]}`) o una casa suelta se rechazan.
- Cada casa debe traer todas sus claves, con valores del tipo correcto o `null`.

En `/docs` el cuerpo viene prellenado con dos casas de ejemplo (`Id` 1461 y 1462 de `test.csv`).

**Salida:** un arreglo con una predicción por casa, **en el mismo orden de entrada**:

- `uuid`: identificador único de cada predicción (uno distinto por casa).
- `SalePrice`: precio estimado en dólares.
- `timestamp`: fecha y hora de la solicitud (igual para todas las casas).
- `prediccion_valida`: `true` si `SalePrice` es un número finito entre 10,000 y 2,000,000 USD. Las predicciones fuera de ese rango se devuelven con `false` y se registran como error en el log.

```json
[
    {
        "uuid": "5f488c7f-b6dc-47cb-b3f1-49e28f75a188",
        "SalePrice": 121938.22,
        "timestamp": "2026-12-03 18:46:04",
        "prediccion_valida": true
    },
    {
        "uuid": "d79b5098-871a-4515-8661-ad5acad53dab",
        "SalePrice": 154217.47,
        "timestamp": "2026-12-03 18:46:04",
        "prediccion_valida": true
    }
]
```

Si el modelo no devuelve exactamente una predicción por casa, la API responde **500** con el detalle.

El rango de precios coherente y los límites de casas por solicitud se configuran en `app/core/config.py`.

### `POST /saludar`

**Entrada:** `{"name": "Dorotthy"}` · **Salida:** `{"mensaje": "Hola Dorotthy, un saludo", "fecha_hora": "2026-11-26 19:41:39"}`

### Planeados

- `GET /health`: estado del servicio y si el modelo está cargado.

## Pruebas y estilo de código

Desde la raíz del repositorio, con el entorno activado:

```
python -m pytest
python -m ruff check app tests
python -m ruff format --check app tests
```

El código sigue **PEP 8**, verificado con ruff. Las funciones llevan **tipos** en parámetros y retornos, y **docstrings estilo Google**.

## Flujo de trabajo con git

- `main` contiene la versión estable.
- Cada cambio se hace en una rama `feature/<tema>` y llega a `main` mediante un pull request.
- No se versionan: el modelo (`models/*`), los logs (`logs/*`), `.env` ni los entornos virtuales.
