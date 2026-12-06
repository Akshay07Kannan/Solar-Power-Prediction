import math
from datetime import datetime
from pathlib import Path
from typing import Literal

import joblib
import pandas as pd

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from database import get_db_connection
from auth import get_current_user

router = APIRouter(
    prefix="/history",
    tags=["Prediction History"]
)

MODEL_DIR = Path(__file__).resolve().parent / "saved_models"

models = joblib.load(
    MODEL_DIR / "solar_power_models_compressed.pkl"
)

features = joblib.load(
    MODEL_DIR / "model_features.pkl"
)


class HistoryInput(BaseModel):
    plant: Literal["plant1", "plant2"]
    ambient_temperature: float = Field(ge=-20, le=70)
    module_temperature: float = Field(ge=-20, le=120)
    irradiation: float = Field(ge=0, le=2)
    prediction_datetime: datetime


def calculate_prediction(data):
    dt = data.prediction_datetime
    hour = dt.hour + dt.minute / 60
    day = dt.timetuple().tm_yday

    values = {
        "AMBIENT_TEMPERATURE": data.ambient_temperature,
        "MODULE_TEMPERATURE": data.module_temperature,
        "IRRADIATION": data.irradiation,
        "HOUR": dt.hour,
        "MINUTE": dt.minute,
        "MONTH": dt.month,
        "DAY_OF_YEAR": day,
        "HOUR_SIN": math.sin(2 * math.pi * hour / 24),
        "HOUR_COS": math.cos(2 * math.pi * hour / 24),
        "DOY_SIN": math.sin(2 * math.pi * day / 366),
        "DOY_COS": math.cos(2 * math.pi * day / 366)
    }

    df = pd.DataFrame([values])[list(features)]

    ac = float(models[f"{data.plant}_ac"].predict(df)[0])
    dc = float(models[f"{data.plant}_dc"].predict(df)[0])

    return ac, dc


# CREATE: Generate and save prediction
@router.post("/", status_code=201)
def create_prediction(
    data: HistoryInput,
    user=Depends(get_current_user)
):
    ac, dc = calculate_prediction(data)

    conn = get_db_connection()
    cursor = conn.cursor()

    try:
        cursor.execute(
            """
            INSERT INTO prediction_history
            (
                user_id, plant,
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
                data.prediction_datetime.replace(tzinfo=None),
                ac,
                dc
            )
        )

        conn.commit()

        return {
            "message": "Prediction saved successfully",
            "id": cursor.lastrowid,
            "predicted_ac_power": ac,
            "predicted_dc_power": dc
        }

    finally:
        cursor.close()
        conn.close()


# READ: View prediction history
@router.get("/")
def read_history(user=Depends(get_current_user)):
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    try:
        if user["role"] == "admin":
            cursor.execute(
                """
                SELECT p.*, u.name AS user_name
                FROM prediction_history p
                JOIN users u ON p.user_id = u.user_id
                ORDER BY p.id DESC
                """
            )
        else:
            cursor.execute(
                """
                SELECT * FROM prediction_history
                WHERE user_id = %s
                ORDER BY id DESC
                """,
                (user["user_id"],)
            )

        return cursor.fetchall()

    finally:
        cursor.close()
        conn.close()


# UPDATE: Edit inputs and recalculate prediction
@router.put("/{prediction_id}")
def update_prediction(
    prediction_id: int,
    data: HistoryInput,
    user=Depends(get_current_user)
):
    ac, dc = calculate_prediction(data)

    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    try:
        cursor.execute(
            """
            SELECT user_id FROM prediction_history
            WHERE id = %s
            FOR UPDATE
            """,
            (prediction_id,)
        )

        record = cursor.fetchone()

        if not record:
            raise HTTPException(404, "Prediction not found")

        if (
            user["role"] != "admin"
            and record["user_id"] != user["user_id"]
        ):
            raise HTTPException(403, "Access denied")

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
                data.prediction_datetime.replace(tzinfo=None),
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
            "predicted_dc_power": dc
        }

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
            SELECT user_id FROM prediction_history
            WHERE id = %s
            FOR UPDATE
            """,
            (prediction_id,)
        )

        record = cursor.fetchone()

        if not record:
            raise HTTPException(404, "Prediction not found")

        if (
            user["role"] != "admin"
            and record["user_id"] != user["user_id"]
        ):
            raise HTTPException(403, "Access denied")

        cursor.execute(
            "DELETE FROM prediction_history WHERE id = %s",
            (prediction_id,)
        )

        conn.commit()

        return {
            "message": "Prediction deleted successfully"
        }

    finally:
        cursor.close()
        conn.close()
