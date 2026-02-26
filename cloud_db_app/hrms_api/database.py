import os
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.ext.declarative import declarative_base

# In production, we get this from the Cloud environment variables
# Locally, it defaults to your Aiven URI
DATABASE_URL = os.getenv("DATABASE_URL", "<Your Database URL")

# The 'engine' is the actual connection to the cloud
engine = create_engine(DATABASE_URL, pool_size=5)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

# This function ensures the connection is closed after every API call
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()