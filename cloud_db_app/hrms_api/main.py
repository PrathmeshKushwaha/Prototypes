from fastapi import FastAPI, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from sqlalchemy import text
from database import get_db

app = FastAPI()

# IMPORTANT: Allows your Reflex frontend to talk to this API
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], # In production, replace with your frontend URL
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/employees")
def get_workforce(db: Session = Depends(get_db)):
    # Practical Step: Fetching from the VIEW for speed
    result = db.execute(text("SELECT * FROM view_workforce_directory"))
    return [dict(row._mapping) for row in result]

@app.post("/hire")
def hire_candidate(candidate_id: int, position_id: int, salary: float, db: Session = Depends(get_db)):
    try:
        # Practical Step: Calling the Stored Procedure for complex logic
        db.execute(
            text("CALL hire_candidate_simple(:c_id, :p_id, :sal)"),
            {"c_id": candidate_id, "p_id": position_id, "sal": salary}
        )
        db.commit()
        return {"status": "success"}
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=400, detail=str(e))