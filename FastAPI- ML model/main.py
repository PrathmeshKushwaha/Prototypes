import joblib
import numpy as np
from fastapi import FastAPI
from pydantic import BaseModel

# 1. Load the model
# Ensure 'clf.joblib' is in the same folder as this script
model = joblib.load("clf.joblib")

app = FastAPI()

# 2. Define the input schema matching your DataFrame columns
class TelemetryData(BaseModel):
    jerk: float
    snap: float
    acc: float
    react: float

@app.get("/")
def health_check():
    return {"status": "online", "model": "Anti-Cheat Decision Tree"}

@app.post("/predict")
def predict_cheat(data: TelemetryData):
    # Convert input to 2D array for the model
    # Matches the shape: [['jerk', 'snap', 'acc', 'react']]
    input_features = np.array([[data.jerk, data.snap, data.acc, data.react]])
    
    # Predict
    prediction = model.predict(input_features)[0]
    
    # Return human-readable result
    label = "Aimbot Detected" if prediction == 1 else "Legit Player"
    
    return {
        "is_aimbot": int(prediction),
        "label": label
    }