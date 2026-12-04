"""Carga del pipeline de inferencia y generación de predicciones."""

from functools import lru_cache
import logging
from pathlib import Path
from typing import Any

import joblib
import numpy as np
import pandas as pd
from sklearn.pipeline import Pipeline

from app.core.config import PRECIO_MAXIMO, PRECIO_MINIMO, RUTA_PIPELINE

logger = logging.getLogger(__name__)


class PrediccionError(RuntimeError):
    """La salida del modelo no es consistente con la entrada."""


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


def evaluar_predicciones(predicciones: np.ndarray) -> np.ndarray:
    """Marca qué predicciones son coherentes.

    Una predicción es coherente si es un número finito dentro del rango
    ``[PRECIO_MINIMO, PRECIO_MAXIMO]``.

    Args:
        predicciones: Predicciones del modelo en USD.

    Returns:
        Arreglo booleano: ``True`` si la predicción es coherente.
    """
    valores = np.asarray(predicciones, dtype=float)
    return np.isfinite(valores) & (valores >= PRECIO_MINIMO) & (valores <= PRECIO_MAXIMO)


def predecir_varias_filas(casas: list[dict[str, Any]]) -> list[tuple[float, bool]]:
    """Predice ``SalePrice`` de varias casas y marca las predicciones incoherentes.

    Controles de salida:

    - Debe haber exactamente una predicción por casa; si no, se lanza
      :class:`PrediccionError`.
    - Cada predicción se marca como coherente o no (ver
      :func:`evaluar_predicciones`); las incoherentes se registran en el log,
      pero se devuelven igual.

    Args:
        casas: Columnas crudas de cada casa (nombres como en ``test.csv``);
            los faltantes pueden venir como ``None``.

    Returns:
        Por cada casa, en el mismo orden de entrada, una tupla con el precio
        estimado en dólares y si la predicción es coherente.

    Raises:
        PrediccionError: Si el número de predicciones no coincide con el de casas.
    """
    datos = pd.DataFrame.from_records(casas)
    valores = np.asarray(cargar_pipeline().predict(datos), dtype=float)

    if valores.shape != (len(casas),):
        mensaje = (
            f"Predicciones generadas ({valores.size}) distintas a casas recibidas ({len(casas)})"
        )
        logger.error(mensaje)
        raise PrediccionError(mensaje)

    validas = evaluar_predicciones(valores)
    for posicion in np.flatnonzero(~validas):
        logger.error(
            "Predicción incoherente | fila=%d | Id=%s | SalePrice=%s | rango esperado [%s, %s]",
            posicion,
            casas[posicion].get("Id"),
            valores[posicion],
            PRECIO_MINIMO,
            PRECIO_MAXIMO,
        )
    logger.info(
        "Predicción por lotes | casas: %d | coherentes: %d | incoherentes: %d",
        len(casas),
        int(validas.sum()),
        int((~validas).sum()),
    )
    return [(float(valor), bool(valida)) for valor, valida in zip(valores, validas)]
