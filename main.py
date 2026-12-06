from fastapi import FastAPI

app = FastAPI(
    title="Solar Power Prediction API",
    description="API for solar power generation prediction",
    version="1.0"
)

@app.get("/")
def home():
    return {
        "message": "Solar Power Prediction API is running!"
    }

@app.get("/health")
def health_check():
    return {
        "status": "healthy"
    }

