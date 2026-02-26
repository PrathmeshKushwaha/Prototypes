# app/create_tables.py

from database import engine, Base

# IMPORTANT: import the model
from models.student import Student

def create_tables():
    Base.metadata.create_all(bind=engine)

if __name__ == "__main__":
    create_tables()
    print("Tables created successfully")
