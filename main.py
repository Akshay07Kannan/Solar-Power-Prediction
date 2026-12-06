from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from pathlib import Path
from database import get_db_connection
from auth import router as auth_router
from history import router as history_router
import pandas as pd
import logging

app = FastAPI(
    title="Solar Power Prediction API",
    version="1.4"
)

# Allow GitHub Pages frontend to access FastAPI
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "https://akshay07kannan.github.io"
    ],
    allow_credentials=False,
    allow_methods=["GET", "POST", "PUT", "DELETE"],
    allow_headers=["*"]
)

# Register authentication routes
app.include_router(auth_router)

# Register prediction history and CRUD routes
app.include_router(history_router)

# Reuse trained ML models from history.py
from history import models, features


# Prediction input schema
class PredictionInput(BaseModel):
    AMBIENT_TEMPERATURE: float
    MODULE_TEMPERATURE: float
    IRRADIATION: float
    HOUR: int
    MINUTE: int
    MONTH: int
    DAY_OF_YEAR: int
    HOUR_SIN: float
    HOUR_COS: float
    DOY_SIN: float
    DOY_COS: float


# Home endpoint
@app.get("/")
def home():
    return {
        "message": "Solar Power Prediction API is running!"
    }


# ML model health check
@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "models": list(models.keys())
    }


# Solar power prediction
@app.post("/predict")
def predict(data: PredictionInput):
    input_df = pd.DataFrame([data.model_dump()])
    input_df = input_df[list(features)]

    predictions = {}

    for name, model in models.items():
        predictions[name] = float(
            model.predict(input_df)[0]
        )

    return {"predictions": predictions}


# MySQL database health check
@app.get("/db-health")
def database_health():
    connection = None
    cursor = None

    try:
        connection = get_db_connection()
        cursor = connection.cursor()

        cursor.execute("SELECT DATABASE(), VERSION()")
        result = cursor.fetchone()

        return {
            "status": "connected",
            "database": result[0],
            "mysql_version": result[1]
        }

    except Exception:
        logging.exception("Database connection failed")

        raise HTTPException(
            status_code=503,
            detail="Database connection failed"
        )

    finally:
        if cursor is not None:
            cursor.close()

        if connection is not None:
            connection.close()
