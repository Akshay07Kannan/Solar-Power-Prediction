
import math
from datetime import datetime
from pathlib import Path
from typing import Literal

import joblib
import pandas as pd

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field, ConfigDict
from database import get_db_connection
from auth import get_current_user


router = APIRouter(
    prefix="/history",
    tags=["Prediction History"]
)


# Load trained models

MODEL_DIR = Path(__file__).resolve().parent / "saved_models"

models = joblib.load(
    MODEL_DIR / "solar_power_models_compressed.pkl"
)

features = joblib.load(
    MODEL_DIR / "model_features.pkl"
)


# Prediction input validation

class HistoryInput(BaseModel):

    model_config = ConfigDict(allow_inf_nan=False)

    plant: Literal["plant1", "plant2"]

    ambient_temperature: float = Field(ge=-20, le=70)

    module_temperature: float = Field(ge=-20, le=120)

    irradiation: float = Field(ge=0, le=2)

    prediction_datetime: datetime


# Intelligent environmental analysis

def analyze_conditions(
    ambient_temperature,
    module_temperature,
    irradiation,
    hour
):

    warnings = []
    recommendations = []

    if irradiation == 0:

        recommendations.append(
            "Zero irradiation detected. Expected solar "
            "generation is zero."
        )

    elif irradiation < 0.2:

        recommendations.append(
            "Low irradiation detected. Solar power "
            "generation may be limited."
        )

    elif irradiation >= 0.8:

        recommendations.append(
            "High irradiation detected. Conditions may "
            "support increased solar generation."
        )

    else:

        recommendations.append(
            "Moderate irradiation detected. Solar "
            "generation depends on plant conditions."
        )

    # Approximate nighttime screening

    if (hour < 5 or hour >= 20) and irradiation > 0.05:

        warnings.append(
            "Positive irradiation at an unusual nighttime "
            "hour. Verify the timestamp, location and "
            "irradiation measurement."
        )

    # Temperature advisory

    if module_temperature >= 65:

        warnings.append(
            "High module temperature detected. Elevated "
            "panel temperature may reduce efficiency."
        )

        recommendations.append(
            "Monitor panel temperature and ventilation."
        )

    # Environmental consistency

    if (
        irradiation >= 0.5
        and module_temperature < ambient_temperature - 5
    ):

        warnings.append(
            "Module temperature is unusually low relative "
            "to ambient temperature under strong irradiation. "
            "Verify sensor readings."
        )

    if irradiation > 1.2:

        warnings.append(
            "Unusually high irradiation value. Verify "
            "measurement units and sensor readings."
        )

    return {
        "status": "warning" if warnings else "valid",
        "warnings": warnings,
        "recommendations": recommendations
    }


# Shared feature engineering

def build_features(
    ambient_temperature,
    module_temperature,
    irradiation,
    hour,
    minute,
    month,
    day
):

    fractional_hour = hour + minute / 60

    return {

        "AMBIENT_TEMPERATURE": ambient_temperature,

        "MODULE_TEMPERATURE": module_temperature,

        "IRRADIATION": irradiation,

        "HOUR": hour,

        "MINUTE": minute,

        "MONTH": month,

        "DAY_OF_YEAR": day,

        "HOUR_SIN": math.sin(
            2 * math.pi * fractional_hour / 24
        ),

        "HOUR_COS": math.cos(
            2 * math.pi * fractional_hour / 24
        ),

        "DOY_SIN": math.sin(
            2 * math.pi * day / 366
        ),

        "DOY_COS": math.cos(
            2 * math.pi * day / 366
        )

    }


# Shared prediction engine

def predict_power(values, model_names=None):

    if model_names is None:
        model_names = list(models.keys())

    # Physical consistency rule:
    # No incident solar irradiation means
    # no expected photovoltaic generation.

    if values["IRRADIATION"] == 0:

        return {
            name: 0.0
            for name in model_names
        }

    df = pd.DataFrame([values])[list(features)]

    predictions = {}

    for name in model_names:

        prediction = float(
            models[name].predict(df)[0]
        )

        if not math.isfinite(prediction):

            raise HTTPException(
                status_code=500,
                detail="Invalid model prediction"
            )

        # Prevent negative generation predictions

        predictions[name] = max(0.0, prediction)

    return predictions


# Calculate authenticated prediction

def calculate_prediction(data):

    dt = data.prediction_datetime

    day = dt.timetuple().tm_yday

    values = build_features(
        data.ambient_temperature,
        data.module_temperature,
        data.irradiation,
        dt.hour,
        dt.minute,
        dt.month,
        day
    )

    ac_key = f"{data.plant}_ac"
    dc_key = f"{data.plant}_dc"

    predictions = predict_power(
        values,
        [ac_key, dc_key]
    )

    return (
        predictions[ac_key],
        predictions[dc_key]
    )


def get_prediction_analysis(data):

    return analyze_conditions(
        data.ambient_temperature,
        data.module_temperature,
        data.irradiation,
        data.prediction_datetime.hour
    )


# CREATE: Generate and save prediction

@router.post("/", status_code=201)
def create_prediction(
    data: HistoryInput,
    user=Depends(get_current_user)
):

    ac, dc = calculate_prediction(data)

    analysis = get_prediction_analysis(data)

    conn = get_db_connection()
    cursor = conn.cursor()

    try:

        cursor.execute(
            """
            INSERT INTO prediction_history
            (
                user_id,
                plant,
                ambient_temperature,
                module_temperature,
                irradiation,
                prediction_datetime,
                predicted_ac_power,
                predicted_dc_power
            )
            VALUES (%s,%s,%s,%s,%s,%s,%s,%s)
            """,
            (
                user["user_id"],
                data.plant,
                data.ambient_temperature,
                data.module_temperature,
                data.irradiation,
                data.prediction_datetime.replace(
                    tzinfo=None
                ),
                ac,
                dc
            )
        )

        conn.commit()

        return {

            "message": "Prediction saved successfully",

            "id": cursor.lastrowid,

            "predicted_ac_power": ac,

            "predicted_dc_power": dc,

            "analysis": analysis

        }

    except Exception:

        conn.rollback()
        raise

    finally:

        cursor.close()
        conn.close()


# READ: View prediction history

@router.get("/")
def read_history(
    user=Depends(get_current_user)
):

    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    try:

        if user["role"] == "admin":

            cursor.execute(
                """
                SELECT p.*, u.name AS user_name
                FROM prediction_history p
                JOIN users u
                    ON p.user_id = u.user_id
                ORDER BY p.id DESC
                """
            )

        else:

            cursor.execute(
                """
                SELECT *
                FROM prediction_history
                WHERE user_id = %s
                ORDER BY id DESC
                """,
                (user["user_id"],)
            )

        return cursor.fetchall()

    finally:

        cursor.close()
        conn.close()


# UPDATE: Edit and recalculate prediction

@router.put("/{prediction_id}")
def update_prediction(
    prediction_id: int,
    data: HistoryInput,
    user=Depends(get_current_user)
):

    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    try:

        cursor.execute(
            """
            SELECT user_id
            FROM prediction_history
            WHERE id = %s
            FOR UPDATE
            """,
            (prediction_id,)
        )

        record = cursor.fetchone()

        if not record:

            raise HTTPException(
                404,
                "Prediction not found"
            )

        if (
            user["role"] != "admin"
            and record["user_id"] != user["user_id"]
        ):

            raise HTTPException(
                403,
                "Access denied"
            )

        ac, dc = calculate_prediction(data)

        analysis = get_prediction_analysis(data)

        cursor.execute(
            """
            UPDATE prediction_history
            SET plant = %s,
                ambient_temperature = %s,
                module_temperature = %s,
                irradiation = %s,
                prediction_datetime = %s,
                predicted_ac_power = %s,
                predicted_dc_power = %s
            WHERE id = %s
            """,
            (
                data.plant,
                data.ambient_temperature,
                data.module_temperature,
                data.irradiation,
                data.prediction_datetime.replace(
                    tzinfo=None
                ),
                ac,
                dc,
                prediction_id
            )
        )

        conn.commit()

        return {

            "message": "Prediction updated successfully",

            "id": prediction_id,

            "predicted_ac_power": ac,

            "predicted_dc_power": dc,

            "analysis": analysis

        }

    except Exception:

        conn.rollback()
        raise

    finally:

        cursor.close()
        conn.close()


# DELETE: Remove prediction record

@router.delete("/{prediction_id}")
def delete_prediction(
    prediction_id: int,
    user=Depends(get_current_user)
):

    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    try:

        cursor.execute(
            """
            SELECT user_id
            FROM prediction_history
            WHERE id = %s
            FOR UPDATE
            """,
            (prediction_id,)
        )

        record = cursor.fetchone()

        if not record:

            raise HTTPException(
                404,
                "Prediction not found"
            )

        if (
            user["role"] != "admin"
            and record["user_id"] != user["user_id"]
        ):

            raise HTTPException(
                403,
                "Access denied"
            )

        cursor.execute(
            """
            DELETE FROM prediction_history
            WHERE id = %s
            """,
            (prediction_id,)
        )

        conn.commit()

        return {

            "message": "Prediction deleted successfully"

        }

    except Exception:

        conn.rollback()
        raise

    finally:

        cursor.close()
        conn.close()
