
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from pathlib import Path
import joblib
import pandas as pd

app = FastAPI(
    title="Solar Power Prediction API",
    version="1.1"
)

# Allow GitHub Pages frontend to access FastAPI
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "https://akshay07kannan.github.io"
    ],
    allow_credentials=False,
    allow_methods=["GET", "POST"],
    allow_headers=["*"]
)

MODEL_DIR = Path(__file__).resolve().parent / "saved_models"

models = joblib.load(
    MODEL_DIR / "solar_power_models_compressed.pkl"
)

features = joblib.load(
    MODEL_DIR / "model_features.pkl"
)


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


@app.get("/")
def home():
    return {
        "message": "Solar Power Prediction API is running!"
    }


@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "models": list(models.keys())
    }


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
