"""Configuración de la API: rutas de archivos y límites de validación."""

from pathlib import Path

RAIZ_PROYECTO = Path(__file__).resolve().parents[2]
CARPETA_MODELOS = RAIZ_PROYECTO / "models"

# Pipeline completo de proyecto_pd: MatchVariables (selecciona las 30 features)
# -> ingeniería de características -> GradientBoosting.
RUTA_PIPELINE = CARPETA_MODELOS / "pipeline_inferencia.joblib"

# Rango de precios considerado coherente (USD), el mismo de proyecto_pd/scripts/inferencia.py.
# En train SalePrice va de 34,900 a 755,000; se deja margen para casas fuera de ese rango.
PRECIO_MINIMO = 10_000.0
PRECIO_MAXIMO = 2_000_000.0

# Cantidad de casas permitida por solicitud en /predict_multiple_rows.
MIN_CASAS_POR_SOLICITUD = 1
MAX_CASAS_POR_SOLICITUD = 1000
