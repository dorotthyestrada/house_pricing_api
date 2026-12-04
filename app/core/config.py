"""Configuración de la API: rutas de archivos."""

from pathlib import Path

RAIZ_PROYECTO = Path(__file__).resolve().parents[2]
CARPETA_MODELOS = RAIZ_PROYECTO / "models"

# Pipeline completo de proyecto_pd: MatchVariables (selecciona las 30 features)
# -> ingeniería de características -> GradientBoosting.
RUTA_PIPELINE = CARPETA_MODELOS / "pipeline_inferencia.joblib"
