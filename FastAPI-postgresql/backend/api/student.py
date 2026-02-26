# app/api/student.py
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from database import get_db
from schemas.student import StudentCreate, StudentRead, StudentUpdate
from crud.student import (
    create_student,
    get_student,
    get_students,
    update_student,
    delete_student,
)

router = APIRouter(
    prefix="/students",
    tags=["Students"]
)

@router.post(
    "/",
    response_model=StudentRead,
    status_code=status.HTTP_201_CREATED
)
def create(student: StudentCreate, db: Session = Depends(get_db)):
    return create_student(db, student)

@router.get("/{student_id}", response_model=StudentRead)
def read(student_id: int, db: Session = Depends(get_db)):
    student = get_student(db, student_id)
    if not student:
        raise HTTPException(status_code=404, detail="Student not found")
    return student

@router.get("/", response_model=list[StudentRead])
def read_all(
    skip: int = 0,
    limit: int = 10,
    db: Session = Depends(get_db)
):
    return get_students(db, skip, limit)

@router.put("/{student_id}", response_model=StudentRead)
def update(
    student_id: int,
    data: StudentUpdate,
    db: Session = Depends(get_db)
):
    student = update_student(db, student_id, data)
    if not student:
        raise HTTPException(404, "Student not found")
    return student

@router.delete(
    "/{student_id}",
    status_code=status.HTTP_204_NO_CONTENT
)
def delete(student_id: int, db: Session = Depends(get_db)):
    if not delete_student(db, student_id):
        raise HTTPException(404, "Student not found")

