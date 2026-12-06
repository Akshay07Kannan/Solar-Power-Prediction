import datetime as dt
import numpy as np
import requests
import streamlit as st

API_URL = "https://solar-power-prediction-pzq0.onrender.com/predict"

st.set_page_config(
    page_title="Solar Power Predictor",
    page_icon="☀️",
    layout="centered"
)

st.title("☀️ Solar Power Generation Prediction")

st.write(
    "Predict AC and DC solar power using "
    "trained Random Forest models."
)

plant = st.selectbox(
    "Select Solar Plant",
    ["Plant 1", "Plant 2"]
)

col1, col2 = st.columns(2)

with col1:
    ambient = st.number_input(
        "Ambient Temperature (°C)",
        value=28.0,
        step=0.5
    )

    irradiation = st.number_input(
        "Irradiation (dataset units)",
        min_value=0.0,
        value=0.65,
        step=0.05
    )

with col2:
    module = st.number_input(
        "Module Temperature (°C)",
        value=35.0,
        step=0.5
    )

    date_value = st.date_input(
        "Prediction Date",
        value=dt.date(2020, 6, 1)
    )

time_value = st.time_input(
    "Prediction Time",
    value=dt.time(12, 0)
)

if st.button(
    "Predict Solar Power",
    type="primary",
    use_container_width=True
):

    hour = time_value.hour
    minute = time_value.minute
    day = date_value.timetuple().tm_yday

    fractional_hour = hour + minute / 60

    data = {
        "AMBIENT_TEMPERATURE": ambient,
        "MODULE_TEMPERATURE": module,
        "IRRADIATION": irradiation,
        "HOUR": hour,
        "MINUTE": minute,
        "MONTH": date_value.month,
        "DAY_OF_YEAR": day,
        "HOUR_SIN": float(np.sin(
            2 * np.pi * fractional_hour / 24
        )),
        "HOUR_COS": float(np.cos(
            2 * np.pi * fractional_hour / 24
        )),
        "DOY_SIN": float(np.sin(
            2 * np.pi * day / 366
        )),
        "DOY_COS": float(np.cos(
            2 * np.pi * day / 366
        ))
    }

    try:
        with st.spinner("Predicting solar power..."):
            response = requests.post(
                API_URL,
                json=data,
                timeout=120
            )

            response.raise_for_status()
            predictions = response.json()["predictions"]

        prefix = "plant1" if plant == "Plant 1" else "plant2"

        dc = predictions[f"{prefix}_dc"]
        ac = predictions[f"{prefix}_ac"]

        st.success("Prediction Successful!")

        c1, c2 = st.columns(2)

        c1.metric("Predicted DC Power", f"{dc:,.2f}")
        c2.metric("Predicted AC Power", f"{ac:,.2f}")

        st.caption("Power values are in dataset units.")

        with st.expander("View All Model Predictions"):
            st.json(predictions)

    except Exception as e:
        st.error(f"Prediction failed: {e}")

st.divider()

st.caption(
    "Random Forest | FastAPI | Render Cloud"
)

st.caption(
    "Predictions are estimates, not guarantees."
)
