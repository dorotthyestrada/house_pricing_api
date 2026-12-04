"""Rutas de predicción: una casa (``/predict_one_row``) o varias (``/predict_multiple_rows``)."""

from datetime import datetime
from typing import Annotated
from uuid import uuid4

from fastapi import APIRouter, Body, HTTPException, status

from app.core.config import MAX_CASAS_POR_SOLICITUD, MIN_CASAS_POR_SOLICITUD
from app.schemas.prediccion import (
    EJEMPLO_CASA,
    EJEMPLO_CASA_2,
    CasaEntrada,
    PrediccionFilaSalida,
    PrediccionSalida,
)
from app.services.prediccion import PrediccionError, predecir_una_fila, predecir_varias_filas

router = APIRouter(tags=["predicción"])

FORMATO_TIMESTAMP = "%Y-%m-%d %H:%M:%S"


@router.post("/predict_one_row", response_model=PrediccionSalida)
def predict_one_row(casa: CasaEntrada) -> PrediccionSalida:
    """Predice el precio de venta (``SalePrice``) de una casa.

    Args:
        casa: Todas las columnas crudas de la casa.

    Returns:
        El identificador único de la predicción, el precio en dólares y la
        fecha y hora de la solicitud.
    """
    timestamp = datetime.now().strftime(FORMATO_TIMESTAMP)
    sale_price = predecir_una_fila(casa.model_dump(by_alias=True))
    return PrediccionSalida(uuid=uuid4(), SalePrice=sale_price, timestamp=timestamp)


@router.post("/predict_multiple_rows", response_model=list[PrediccionFilaSalida])
def predict_multiple_rows(
    casas: Annotated[
        list[CasaEntrada],
        Body(
            min_length=MIN_CASAS_POR_SOLICITUD,
            max_length=MAX_CASAS_POR_SOLICITUD,
            examples=[[EJEMPLO_CASA, EJEMPLO_CASA_2]],
        ),
    ],
) -> list[PrediccionFilaSalida]:
    """Predice el precio de venta (``SalePrice``) de varias casas a la vez.

    El body es un arreglo JSON de casas (sin clave que lo envuelva), cada una
    con todas sus columnas crudas. Se aceptan entre ``MIN_CASAS_POR_SOLICITUD``
    y ``MAX_CASAS_POR_SOLICITUD`` casas; fuera de ese rango la API responde 422.

    Args:
        casas: Lista de casas a predecir.

    Returns:
        Una predicción por casa, en el mismo orden de entrada, con su propio
        ``uuid``, el precio en dólares, la fecha y hora de la solicitud y si
        la predicción es coherente.

    Raises:
        HTTPException: 500 si el modelo no devuelve una predicción por casa.
    """
    timestamp = datetime.now().strftime(FORMATO_TIMESTAMP)
    try:
        resultados = predecir_varias_filas([casa.model_dump(by_alias=True) for casa in casas])
    except PrediccionError as error:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=str(error)
        ) from error
    return [
        PrediccionFilaSalida(
            uuid=uuid4(), SalePrice=sale_price, timestamp=timestamp, prediccion_valida=valida
        )
        for sale_price, valida in resultados
    ]
