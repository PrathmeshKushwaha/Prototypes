# main.py

import joblib
import pandas as pd
from fastapi import FastAPI
from pydantic import BaseModel


# -------------------------
# Load trained pipeline
# -------------------------
MODEL_PATH = "placement_pipeline.joblib"
model = joblib.load(MODEL_PATH)

app = FastAPI()


# -------------------------
# Pydantic Input Schema
# (Matches training dataset column names exactly)
# -------------------------
class StudentData(BaseModel):
    age: int
    gender: str
    cgpa: float
    branch: str
    college_tier: str
    internships_count: int
    projects_count: int
    certifications_count: int
    coding_skill_score: float
    aptitude_score: float
    communication_skill_score: float
    logical_reasoning_score: float
    hackathons_participated: int
    github_repos: int
    linkedin_connections: int
    mock_interview_score: float
    attendance_percentage: float
    backlogs: int
    extracurricular_score: float
    leadership_score: float
    volunteer_experience: str
    sleep_hours: float
    study_hours_per_day: float


# -------------------------
# Prediction Endpoint
# -------------------------
@app.post("/predict")
def predict(data: StudentData):
    # Convert Pydantic object → dict → DataFrame
    # Column names remain identical to training data
    input_df = pd.DataFrame([data.model_dump()])

    # Model prediction
    prediction = model.predict(input_df)[0]

    # Map numeric output to label
    result = "Placed" if prediction == 1 else "Not Placed"

    return {"placement_status": result}
