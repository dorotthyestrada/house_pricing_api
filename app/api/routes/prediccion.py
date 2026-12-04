"""Ruta ``/predict_one_row``: predicción del precio de una sola casa."""

from datetime import datetime
from uuid import uuid4

from fastapi import APIRouter

from app.schemas.prediccion import CasaEntrada, PrediccionSalida
from app.services.prediccion import predecir_una_fila

router = APIRouter(tags=["predicción"])


@router.post("/predict_one_row", response_model=PrediccionSalida)
def predict_one_row(casa: CasaEntrada) -> PrediccionSalida:
    """Predice el precio de venta (``SalePrice``) de una casa.

    Args:
        casa: Todas las columnas crudas de la casa.

    Returns:
        El identificador único de la predicción, el precio en dólares y la
        fecha y hora de la solicitud.
    """
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    sale_price = predecir_una_fila(casa.model_dump(by_alias=True))
    return PrediccionSalida(uuid=uuid4(), SalePrice=sale_price, timestamp=timestamp)
