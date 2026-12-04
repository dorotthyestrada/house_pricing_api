"""Ruta de ejemplo ``/saludar``."""

from datetime import datetime
import logging

from fastapi import APIRouter

from app.schemas.saludo import SaludoEntrada, SaludoSalida

logger = logging.getLogger(__name__)

router = APIRouter(tags=["ejemplo"])


@router.post("/saludar", response_model=SaludoSalida)
def saludar(entrada: SaludoEntrada) -> SaludoSalida:
    """Devuelve un saludo personalizado con la fecha y hora de la respuesta.

    Args:
        entrada: Cuerpo de la petición con el nombre a saludar.

    Returns:
        El mensaje de saludo y la estampa de tiempo.
    """
    fecha_hora = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    logger.info("Saludo generado para '%s'", entrada.name)
    return SaludoSalida(mensaje=f"Hola {entrada.name}, un saludo", fecha_hora=fecha_hora)
