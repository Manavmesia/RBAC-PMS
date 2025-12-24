import os
from pathlib import Path

class Config:
    SECRET_KEY = os.getenv("SECRET_KEY", "rbac-secret")
    # Default to PostgreSQL; override with DATABASE_URL as needed.
    SQLALCHEMY_DATABASE_URI = os.getenv(
        "DATABASE_URL",
        "postgresql://postgres:password@localhost:5432/rbac_db"
    )
    SQLALCHEMY_TRACK_MODIFICATIONS = False
