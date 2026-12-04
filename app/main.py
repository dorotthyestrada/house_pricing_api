"""Punto de entrada de la API: crea la aplicación FastAPI y registra las rutas.

Se ejecuta con ``uvicorn app.main:app``.
"""

from fastapi import FastAPI

from app.api.routes import prediccion, saludo

app = FastAPI(
    title="House Pricing API",
    description="API de predicción en línea de precios de casas (House Prices).",
    version="0.1.0",
)

app.include_router(saludo.router)
app.include_router(prediccion.router)
