# app/schemas/student.py
from pydantic import BaseModel, EmailStr

class StudentBase(BaseModel):
    name: str
    email: EmailStr

class StudentCreate(StudentBase):
    pass

class StudentUpdate(BaseModel):
    name: str | None = None
    is_active: bool | None = None

class StudentRead(StudentBase):
    id: int
    is_active: bool

    class Config:
        from_attributes = True
