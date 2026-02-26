from fastapi import FastAPI

from api.student import router as student_router

app = FastAPI(
    title="LMS Backend",
    description="Student module for LMS",
    version="1.0.0"
)

app.include_router(student_router)
