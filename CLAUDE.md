# CLAUDE.md — house_pricing_api

Contexto para sesiones de Claude Code que trabajen en este repositorio.

## Qué es

API (FastAPI) para generar **predicciones en línea** de `SalePrice` del dataset House Prices (Kaggle). Sirve el modelo ganador entrenado en el repositorio hermano **`proyecto_pd`** (`C:\Users\doty_\Documents\PD\Proyecto\proyecto_pd`), donde se hizo todo el trabajo de investigación y desarrollo: EDA, ingeniería de características, torneo de modelos, MLflow e inferencia. **Su `SIGUIENTE_SESION.md` tiene el contexto completo del modelo.**

## Estado actual (2026-11-26, actualizado)

- Endpoints implementados (sin pruebas todavía):
  - `POST /saludar`: ejemplo. Recibe `{"name": ...}` y devuelve `mensaje` y `fecha_hora`.
  - `POST /predict_one_row`: predicción de una casa. Recibe las 80 columnas crudas de `test.csv` y devuelve `uuid` (UUID4 nuevo por solicitud), `SalePrice` (USD) y `timestamp` (momento de la solicitud, `AAAA-MM-DD HH:MM:SS`).
- Aún **no** hay: `/health`, predicción por lotes, control de rango coherente, errores propios, logging a archivo en `logs/` ni pruebas.
- Git: `main` tiene el commit de la estructura inicial; los endpoints están en la rama `feature/predict-one-row` (ambas subidas a `origin`, https://github.com/dorotthyestrada/house_pricing_api, público). Falta el pull request de `feature/predict-one-row` a `main`.
- No hay un entorno propio creado. Para ejecutar código se puede usar el del proyecto de I+D, que tiene las mismas versiones fijadas en `requirements.txt` salvo `httpx`, que no está instalado: `C:\Users\doty_\anaconda3\envs\env_house_pricing\python.exe`.

**Pendientes a confirmar con la usuaria antes de implementar:** `GET /health`, control de rango coherente, códigos de error, logging a archivo y pruebas (`TestClient` requiere `httpx`, que no está en el entorno).

## Estructura

| Ruta | Responsabilidad |
|---|---|
| `app/main.py` | Crea la app FastAPI y registra los routers (`uvicorn app.main:app`) |
| `app/api/routes/` | Solo la capa HTTP: recibe, llama al servicio y responde (`saludo.py`, `prediccion.py`) |
| `app/schemas/` | Esquemas pydantic de entrada y salida (`saludo.py`, `prediccion.py`) |
| `app/services/` | Carga del pipeline (una sola vez, `lru_cache`) y predicción; no depende de FastAPI |
| `app/core/` | Configuración (`config.py`: `RUTA_PIPELINE`) y, a futuro, logging |
| `models/` | `pipeline_inferencia.joblib` (el que usa la API) y `modelo_ganador.joblib` (**no se versionan**; `.gitignore` excluye `/models/*`) |
| `logs/` | Logs de la API (no se versionan) |
| `tests/` | Pruebas pytest |

## Contrato del modelo (`models/pipeline_inferencia.joblib`)

- **Qué es:** un `sklearn.pipeline.Pipeline` con los pasos `seleccionar_features` (`MatchVariables`), `features` (ingeniería de características de feature-engine) y `modelo` (`GradientBoostingRegressor`, `learning_rate=0.03`, `max_depth=3`, 500 árboles, `subsample=0.8`). Entrenado con train + validación (1460 casas). RMSE de validación: 26,577 USD (NRMSE 0.0369).
- **`modelo_ganador.joblib`** es el mismo pipeline **sin** `MatchVariables` (solo `features` y `modelo`): exige exactamente las 30 columnas. La API **no** lo usa.
- **Entrada:** un `pandas.DataFrame` con las columnas crudas de `test.csv`. `MatchVariables` (`missing_values="ignore"`) selecciona y ordena **estas 30 features** y descarta el resto; si falta alguna, la agrega como NaN. Por eso la API exige las 80 columnas en el esquema pydantic (`CasaEntrada`), aunque el modelo use solo 30.
  - **Numéricas (20):** GrLivArea, GarageArea, TotalBsmtSF, 1stFlrSF, YearBuilt, YearRemodAdd, GarageYrBlt, MasVnrArea, BsmtFinSF1, LotFrontage, OverallQual, GarageCars, FullBath, TotRmsAbvGrd, MSSubClass, Fireplaces, OverallCond, HalfBath, BedroomAbvGr, BsmtFullBath.
  - **Categóricas (10):** Neighborhood, ExterQual, BsmtQual, KitchenQual, GarageFinish, FireplaceQu, Foundation, GarageType, BsmtFinType1, HeatingQC.
  - **Faltantes:** se permiten; el pipeline los imputa. `FireplaceQu` se descarta internamente, pero la columna debe venir.
  - **Categorías nuevas:** las nominales nuevas se agrupan como `Rare`; las ordinales nuevas (escala Po/Fa/TA/Gd/Ex) se codifican como -1.
  - `MSSubClass` es numérica en los datos, pero el pipeline la trata como categoría.
- **Salida:** `SalePrice` en **dólares** (el modelo **no** usa logaritmo).
- **Imputación reproducible:** `RandomSampleImputer` usa `seed="observation"` (con GrLivArea, YearBuilt y OverallQual), así que la predicción de una casa no depende del lote.
- **Cómo obtenerlo:** copiar `..\proyecto_pd\models\pipeline_inferencia.joblib` a `models\`. Si no existe, se genera ejecutando en orden los notebooks 2.0, 3.0 y 4.0 de `proyecto_pd`.
- **Verificación:** `/predict_one_row` con la casa `Id=1461` (ejemplo del esquema) devuelve 121,938.22 USD, igual que `proyecto_pd/data/processed/predicciones_test.csv`.
- **Versiones:** cargar el `.joblib` exige las mismas versiones del entrenamiento, fijadas en `requirements.txt`: scikit-learn 1.9.1, feature-engine 1.9.4, pandas 3.1.0, numpy 2.4.6 y joblib 1.6.0. **No cambiarlas sin reentrenar.**
- **Seguridad:** cargar un `.joblib` ejecuta código; cargar solo modelos del propio proyecto.

**Referencia útil:** `proyecto_pd/scripts/inferencia.py` (y `proyecto_pd/tests/test_inferencia.py`, 25 pruebas) ya implementa validación de entrada, errores propios (`EntradaInferenciaError`, `PrediccionError`), control de coherencia (precio finito en [10,000, 2,000,000] USD), logging con estampa de tiempo y la interfaz `predecir_registros(list[dict]) -> list[dict]`. Usa el mismo `pipeline_inferencia.joblib` que la API. Sirve como base para los pendientes, pero hay que confirmar con la usuaria qué se reutiliza.

## Comandos

Desde la raíz de este repositorio:

```
C:\Users\doty_\anaconda3\envs\env_house_pricing\python.exe -m pytest
C:\Users\doty_\anaconda3\envs\env_house_pricing\python.exe -m ruff check app tests
C:\Users\doty_\anaconda3\envs\env_house_pricing\python.exe -m ruff format --check app tests
C:\Users\doty_\anaconda3\envs\env_house_pricing\python.exe -m uvicorn app.main:app --reload
```

## Convenciones y forma de trabajo (acordadas con la usuaria)

- **Idioma:** español en las respuestas, los comentarios, los docstrings y los nombres del dominio.
- **Código:** PEP 8 (verificado con ruff, línea de 99), **tipos** en todos los parámetros y retornos, **docstrings estilo Google** y `logging` estándar.
- **No asumir:** ante decisiones de diseño o metodología, **preguntar antes** (la usuaria lo pide explícitamente). No hacer nada adicional a lo pedido.
- **Dependencias:** toda librería nueva se agrega a `requirements.txt`.
- **Git:**
  - Hacer commit y push **solo cuando se pida**.
  - Hasta ahora la usuaria ha pedido **quitar la línea `Co-Authored-By`** de los commits y no incluir la atribución de Claude en los PR. Confirmar antes de agregarlas.
  - Trabajar en ramas `feature/<tema>` y llevarlas a `main` con un pull request.

## Detalles del entorno (Windows)

- `conda` no está en el PATH de PowerShell; usar directamente el `python.exe` del entorno. `conda run` falla con scripts de varias líneas.
- GitHub CLI (`gh`) **no** está instalado. Git Credential Manager tiene guardada la credencial de GitHub, así que `git push` funciona.
- **Llamadas a la API de GitHub** (crear PR o repositorio): obtener el token con `git credential fill`, pasándole la entrada **desde un archivo** (`cmd /c "git credential fill < archivo"`); por pipe de PowerShell llega vacío. No mostrar ni guardar el token.
- **Mensajes de commit:** escribirlos en un archivo y usar `git commit -F archivo`. PowerShell no pasa bien los here-strings por la entrada estándar.
