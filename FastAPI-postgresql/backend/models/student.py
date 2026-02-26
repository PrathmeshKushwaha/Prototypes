# app/models/student.py
from datetime import date
from sqlalchemy import Column, Integer, String, Boolean
from database import Base

class Student(Base):
    __tablename__ = "students"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False)
    email = Column(String(150), unique=True, index=True, nullable=False)
    is_active = Column(Boolean, default=True)

# somewhere during startup (temporary)
from database import engine
from models.student import Student

Base.metadata.create_all(bind=engine)