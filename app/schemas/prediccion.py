"""Esquemas de entrada y salida de ``/predict_one_row`` y ``/predict_multiple_rows``."""

from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field

# Casa de ejemplo (primera fila de test.csv de Kaggle) para la documentación de la API.
EJEMPLO_CASA = {
    "Id": 1461,
    "MSSubClass": 20,
    "MSZoning": "RH",
    "LotFrontage": 80.0,
    "LotArea": 11622,
    "Street": "Pave",
    "Alley": None,
    "LotShape": "Reg",
    "LandContour": "Lvl",
    "Utilities": "AllPub",
    "LotConfig": "Inside",
    "LandSlope": "Gtl",
    "Neighborhood": "NAmes",
    "Condition1": "Feedr",
    "Condition2": "Norm",
    "BldgType": "1Fam",
    "HouseStyle": "1Story",
    "OverallQual": 5,
    "OverallCond": 6,
    "YearBuilt": 1961,
    "YearRemodAdd": 1961,
    "RoofStyle": "Gable",
    "RoofMatl": "CompShg",
    "Exterior1st": "VinylSd",
    "Exterior2nd": "VinylSd",
    "MasVnrType": None,
    "MasVnrArea": 0.0,
    "ExterQual": "TA",
    "ExterCond": "TA",
    "Foundation": "CBlock",
    "BsmtQual": "TA",
    "BsmtCond": "TA",
    "BsmtExposure": "No",
    "BsmtFinType1": "Rec",
    "BsmtFinSF1": 468,
    "BsmtFinType2": "LwQ",
    "BsmtFinSF2": 144,
    "BsmtUnfSF": 270,
    "TotalBsmtSF": 882,
    "Heating": "GasA",
    "HeatingQC": "TA",
    "CentralAir": "Y",
    "Electrical": "SBrkr",
    "1stFlrSF": 896,
    "2ndFlrSF": 0,
    "LowQualFinSF": 0,
    "GrLivArea": 896,
    "BsmtFullBath": 0,
    "BsmtHalfBath": 0,
    "FullBath": 1,
    "HalfBath": 0,
    "BedroomAbvGr": 2,
    "KitchenAbvGr": 1,
    "KitchenQual": "TA",
    "TotRmsAbvGrd": 5,
    "Functional": "Typ",
    "Fireplaces": 0,
    "FireplaceQu": None,
    "GarageType": "Attchd",
    "GarageYrBlt": 1961.0,
    "GarageFinish": "Unf",
    "GarageCars": 1,
    "GarageArea": 730,
    "GarageQual": "TA",
    "GarageCond": "TA",
    "PavedDrive": "Y",
    "WoodDeckSF": 140,
    "OpenPorchSF": 0,
    "EnclosedPorch": 0,
    "3SsnPorch": 0,
    "ScreenPorch": 120,
    "PoolArea": 0,
    "PoolQC": None,
    "Fence": "MnPrv",
    "MiscFeature": None,
    "MiscVal": 0,
    "MoSold": 6,
    "YrSold": 2010,
    "SaleType": "WD",
    "SaleCondition": "Normal",
}

# Segunda casa de ejemplo (segunda fila de test.csv) para /predict_multiple_rows.
EJEMPLO_CASA_2 = {
    "Id": 1462,
    "MSSubClass": 20,
    "MSZoning": "RL",
    "LotFrontage": 81.0,
    "LotArea": 14267,
    "Street": "Pave",
    "Alley": None,
    "LotShape": "IR1",
    "LandContour": "Lvl",
    "Utilities": "AllPub",
    "LotConfig": "Corner",
    "LandSlope": "Gtl",
    "Neighborhood": "NAmes",
    "Condition1": "Norm",
    "Condition2": "Norm",
    "BldgType": "1Fam",
    "HouseStyle": "1Story",
    "OverallQual": 6,
    "OverallCond": 6,
    "YearBuilt": 1958,
    "YearRemodAdd": 1958,
    "RoofStyle": "Hip",
    "RoofMatl": "CompShg",
    "Exterior1st": "Wd Sdng",
    "Exterior2nd": "Wd Sdng",
    "MasVnrType": "BrkFace",
    "MasVnrArea": 108.0,
    "ExterQual": "TA",
    "ExterCond": "TA",
    "Foundation": "CBlock",
    "BsmtQual": "TA",
    "BsmtCond": "TA",
    "BsmtExposure": "No",
    "BsmtFinType1": "ALQ",
    "BsmtFinSF1": 923,
    "BsmtFinType2": "Unf",
    "BsmtFinSF2": 0,
    "BsmtUnfSF": 406,
    "TotalBsmtSF": 1329,
    "Heating": "GasA",
    "HeatingQC": "TA",
    "CentralAir": "Y",
    "Electrical": "SBrkr",
    "1stFlrSF": 1329,
    "2ndFlrSF": 0,
    "LowQualFinSF": 0,
    "GrLivArea": 1329,
    "BsmtFullBath": 0,
    "BsmtHalfBath": 0,
    "FullBath": 1,
    "HalfBath": 1,
    "BedroomAbvGr": 3,
    "KitchenAbvGr": 1,
    "KitchenQual": "Gd",
    "TotRmsAbvGrd": 6,
    "Functional": "Typ",
    "Fireplaces": 0,
    "FireplaceQu": None,
    "GarageType": "Attchd",
    "GarageYrBlt": 1958.0,
    "GarageFinish": "Unf",
    "GarageCars": 1,
    "GarageArea": 312,
    "GarageQual": "TA",
    "GarageCond": "TA",
    "PavedDrive": "Y",
    "WoodDeckSF": 393,
    "OpenPorchSF": 36,
    "EnclosedPorch": 0,
    "3SsnPorch": 0,
    "ScreenPorch": 0,
    "PoolArea": 0,
    "PoolQC": None,
    "Fence": None,
    "MiscFeature": "Gar2",
    "MiscVal": 12500,
    "MoSold": 6,
    "YrSold": 2010,
    "SaleType": "WD",
    "SaleCondition": "Normal",
}


class CasaEntrada(BaseModel):
    """Una casa con todas las columnas crudas del dataset (las de ``test.csv``).

    Todas las claves son obligatorias, pero sus valores pueden ser ``null``:
    el pipeline imputa los faltantes. Solo se usan las 30 features del modelo;
    el pipeline descarta el resto. Las columnas que empiezan con un dígito
    (``1stFlrSF``, ``2ndFlrSF`` y ``3SsnPorch``) se reciben con ese nombre.
    """

    model_config = ConfigDict(
        populate_by_name=True,
        json_schema_extra={"examples": [EJEMPLO_CASA]},
    )

    Id: int | None
    MSSubClass: int | None
    MSZoning: str | None
    LotFrontage: float | None
    LotArea: int | None
    Street: str | None
    Alley: str | None
    LotShape: str | None
    LandContour: str | None
    Utilities: str | None
    LotConfig: str | None
    LandSlope: str | None
    Neighborhood: str | None
    Condition1: str | None
    Condition2: str | None
    BldgType: str | None
    HouseStyle: str | None
    OverallQual: int | None
    OverallCond: int | None
    YearBuilt: int | None
    YearRemodAdd: int | None
    RoofStyle: str | None
    RoofMatl: str | None
    Exterior1st: str | None
    Exterior2nd: str | None
    MasVnrType: str | None
    MasVnrArea: float | None
    ExterQual: str | None
    ExterCond: str | None
    Foundation: str | None
    BsmtQual: str | None
    BsmtCond: str | None
    BsmtExposure: str | None
    BsmtFinType1: str | None
    BsmtFinSF1: int | None
    BsmtFinType2: str | None
    BsmtFinSF2: int | None
    BsmtUnfSF: int | None
    TotalBsmtSF: int | None
    Heating: str | None
    HeatingQC: str | None
    CentralAir: str | None
    Electrical: str | None
    FirstFlrSF: int | None = Field(..., alias="1stFlrSF")
    SecondFlrSF: int | None = Field(..., alias="2ndFlrSF")
    LowQualFinSF: int | None
    GrLivArea: int | None
    BsmtFullBath: int | None
    BsmtHalfBath: int | None
    FullBath: int | None
    HalfBath: int | None
    BedroomAbvGr: int | None
    KitchenAbvGr: int | None
    KitchenQual: str | None
    TotRmsAbvGrd: int | None
    Functional: str | None
    Fireplaces: int | None
    FireplaceQu: str | None
    GarageType: str | None
    GarageYrBlt: float | None
    GarageFinish: str | None
    GarageCars: int | None
    GarageArea: int | None
    GarageQual: str | None
    GarageCond: str | None
    PavedDrive: str | None
    WoodDeckSF: int | None
    OpenPorchSF: int | None
    EnclosedPorch: int | None
    ThreeSsnPorch: int | None = Field(..., alias="3SsnPorch")
    ScreenPorch: int | None
    PoolArea: int | None
    PoolQC: str | None
    Fence: str | None
    MiscFeature: str | None
    MiscVal: int | None
    MoSold: int | None
    YrSold: int | None
    SaleType: str | None
    SaleCondition: str | None


class PrediccionSalida(BaseModel):
    """Respuesta de ``POST /predict_one_row``.

    Attributes:
        uuid: Identificador único de la predicción (UUID4, uno por solicitud).
        SalePrice: Precio de venta estimado en dólares.
        timestamp: Momento en que se solicitó la predicción (``AAAA-MM-DD HH:MM:SS``).
    """

    uuid: UUID = Field(..., examples=["3f2b8c1e-7a4d-4e9b-9c2a-1d5e6f7a8b9c"])
    SalePrice: float = Field(..., examples=[122000.0])
    timestamp: str = Field(..., examples=["2026-11-26 14:30:05"])


class PrediccionFilaSalida(PrediccionSalida):
    """Predicción de una casa en la respuesta de ``POST /predict_multiple_rows``.

    La respuesta es una lista de estos objetos, en el mismo orden que las
    casas de entrada. Cada fila tiene su propio ``uuid``; el ``timestamp``
    es el de la solicitud, igual para todas.

    Attributes:
        prediccion_valida: ``True`` si ``SalePrice`` es un número finito dentro
            del rango coherente de precios (ver ``app.core.config``).
    """

    prediccion_valida: bool = Field(..., examples=[True])
