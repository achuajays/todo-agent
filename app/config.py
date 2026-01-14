"""Configuration settings for the To-Do Agent application."""

import os
from pydantic_settings import BaseSettings
from dotenv import load_dotenv

load_dotenv()


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""
    
    groq_api_key: str = os.getenv("GROQ_API_KEY", "")
    database_url: str = os.getenv("DATABASE_URL", "sqlite:///./todos.db")
    app_name: str = "To-Do AI Agent"
    debug: bool = True
    
    class Config:
        env_file = ".env"


settings = Settings()
