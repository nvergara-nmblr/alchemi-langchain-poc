import os
from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker

# It's a good practice to use environment variables for database credentials.
# For local development, you can set them in your shell or a .env file.
DATABASE_URL = os.getenv("DATABASE_URL", "postgresql://postgres:123@localhost/alchemi")

engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()