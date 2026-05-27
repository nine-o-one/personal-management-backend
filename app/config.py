import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    SECRET_KEY = os.environ.get("SECRET_KEY", "super-secret-key-change-me")
    
    # Database configuration (using psycopg3 driver)
    DB_USER = os.environ.get("DB_USER", "postgres")
    DB_PASSWORD = os.environ.get("DB_PASSWORD", "postgres")
    DB_HOST = os.environ.get("DB_HOST", "localhost")
    DB_PORT = os.environ.get("DB_PORT", "5432")
    DB_NAME = os.environ.get("DB_NAME", "personal_db")
    
    # We use psycopg as the driver for PostgreSQL (psycopg3)
    SQLALCHEMY_DATABASE_URL = os.environ.get(
        "DATABASE_URL",
        f"postgresql+psycopg://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}"
    )
    
    # JWT Configuration
    JWT_SECRET = os.environ.get("JWT_SECRET", "jwt-secret-key-change-me")
    JWT_ACCESS_TOKEN_EXPIRES = int(os.environ.get("JWT_ACCESS_TOKEN_EXPIRES", 86400)) # 1 day
    
    # Gemini API Key
    GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY", "")
