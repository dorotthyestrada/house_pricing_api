"""Esquemas de entrada y salida del endpoint de ejemplo ``/saludar``."""

from pydantic import BaseModel, Field


class SaludoEntrada(BaseModel):
    """Cuerpo de la petición de ``POST /saludar``.

    Attributes:
        name: Nombre de la persona a saludar.
    """

    name: str = Field(..., min_length=1, examples=["Dorotthy"])


class SaludoSalida(BaseModel):
    """Respuesta de ``POST /saludar``.

    Attributes:
        mensaje: Texto del saludo.
        fecha_hora: Estampa de tiempo de la respuesta (``AAAA-MM-DD HH:MM:SS``).
    """

    mensaje: str = Field(..., examples=["Hola Dorotthy, un saludo"])
    fecha_hora: str = Field(..., examples=["2026-11-26 14:30:05"])
