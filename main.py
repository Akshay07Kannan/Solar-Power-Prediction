
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

from pydantic import BaseModel, Field, ConfigDict

from database import get_db_connection

from auth import router as auth_router

from history import (
    router as history_router,
    models,
    features,
    build_features,
    predict_power,
    analyze_conditions
)

import logging


# Initialize FastAPI

app = FastAPI(
    title="Solar Power Prediction API",
    description=(
        "SolarVision intelligent solar power prediction "
        "system with machine learning, authentication, "
        "prediction validation and cloud MySQL storage."
    ),
    version="1.5"
)


# Allow GitHub Pages frontend to access FastAPI

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "https://akshay07kannan.github.io"
    ],
    allow_credentials=False,
    allow_methods=[
        "GET",
        "POST",
        "PUT",
        "DELETE"
    ],
    allow_headers=["*"]
)


# Register authentication routes

app.include_router(auth_router)


# Register prediction history and CRUD routes

app.include_router(history_router)


# Public prediction input schema

class PredictionInput(BaseModel):

    model_config = ConfigDict(allow_inf_nan=False)

    AMBIENT_TEMPERATURE: float = Field(
        ge=-20,
        le=70
    )

    MODULE_TEMPERATURE: float = Field(
        ge=-20,
        le=120
    )

    IRRADIATION: float = Field(
        ge=0,
        le=2
    )

    HOUR: int = Field(
        ge=0,
        le=23
    )

    MINUTE: int = Field(
        ge=0,
        le=59
    )

    MONTH: int = Field(
        ge=1,
        le=12
    )

    DAY_OF_YEAR: int = Field(
        ge=1,
        le=366
    )

    # Optional for backward compatibility.
    # The backend calculates these independently.

    HOUR_SIN: float | None = None

    HOUR_COS: float | None = None

    DOY_SIN: float | None = None

    DOY_COS: float | None = None


# Home endpoint

@app.get("/")
def home():

    return {

        "message": "Solar Power Prediction API is running!",

        "application": "SolarVision",

        "version": "1.5",

        "features": [

            "Random Forest Prediction",

            "JWT Authentication",

            "Role-Based Authorization",

            "Cloud MySQL Database",

            "Prediction History CRUD",

            "Intelligent Input Validation",

            "Environmental Recommendations"

        ]

    }


# ML model health check

@app.get("/health")
def health_check():

    return {

        "status": "healthy",

        "models": list(models.keys()),

        "model_count": len(models),

        "feature_count": len(features),

        "prediction_validation": "enabled"

    }


# Solar power prediction

@app.post("/predict")
def predict(data: PredictionInput):

    try:

        # Recalculate features on the backend

        values = build_features(

            data.AMBIENT_TEMPERATURE,

            data.MODULE_TEMPERATURE,

            data.IRRADIATION,

            data.HOUR,

            data.MINUTE,

            data.MONTH,

            data.DAY_OF_YEAR

        )

        # Generate predictions for all four models

        predictions = predict_power(values)

        # Environmental analysis

        analysis = analyze_conditions(

            data.AMBIENT_TEMPERATURE,

            data.MODULE_TEMPERATURE,

            data.IRRADIATION,

            data.HOUR

        )

        return {

            "predictions": predictions,

            "analysis": analysis

        }

    except HTTPException:

        raise

    except Exception:

        logging.exception(
            "Solar power prediction failed"
        )

        raise HTTPException(

            status_code=500,

            detail="Unable to generate prediction"

        )


# MySQL database health check

@app.get("/db-health")
def database_health():

    connection = None
    cursor = None

    try:

        connection = get_db_connection()

        cursor = connection.cursor()

        cursor.execute(
            "SELECT DATABASE(), VERSION()"
        )

        result = cursor.fetchone()

        return {

            "status": "connected",

            "database": result[0],

            "mysql_version": result[1]

        }

    except Exception:

        logging.exception(
            "Database connection failed"
        )

        raise HTTPException(

            status_code=503,

            detail="Database connection failed"

        )

    finally:

        if cursor is not None:

            cursor.close()

        if connection is not None:

            connection.close()
