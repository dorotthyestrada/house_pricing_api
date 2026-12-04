"""Carga del pipeline de inferencia y generación de predicciones."""

from functools import lru_cache
import logging
from pathlib import Path
from typing import Any

import joblib
import pandas as pd
from sklearn.pipeline import Pipeline

from app.core.config import RUTA_PIPELINE

logger = logging.getLogger(__name__)


@lru_cache(maxsize=1)
def cargar_pipeline(ruta: Path = RUTA_PIPELINE) -> Pipeline:
    """Carga el pipeline de inferencia una sola vez (queda en caché).

    Args:
        ruta: Ruta del archivo ``.joblib`` con el pipeline completo.

    Returns:
        Pipeline ajustado: selección de features, ingeniería de
        características y modelo ganador.

    Raises:
        FileNotFoundError: Si el archivo del pipeline no existe.
    """
    if not ruta.exists():
        raise FileNotFoundError(f"No se encontró el pipeline en {ruta}")
    pipeline = joblib.load(ruta)
    logger.info("Pipeline cargado desde %s", ruta)
    return pipeline


def predecir_una_fila(casa: dict[str, Any]) -> float:
    """Predice ``SalePrice`` de una casa a partir de sus columnas crudas.

    El primer paso del pipeline (``MatchVariables``) selecciona y ordena las
    30 features que usa el modelo y descarta el resto de las columnas.

    Args:
        casa: Columnas crudas de la casa (nombres como en ``test.csv``);
            los faltantes pueden venir como ``None``.

    Returns:
        Precio de venta estimado en dólares.
    """
    datos = pd.DataFrame([casa])
    prediccion = float(cargar_pipeline().predict(datos)[0])
    logger.info("Predicción generada | Id=%s | SalePrice=%.2f", casa.get("Id"), prediccion)
    return prediccion
