import os
import secrets
from dotenv import load_dotenv

load_dotenv()


class Settings:
    def __init__(self) -> None:
        self.PROJECT_NAME: str = "Automotive Spare Parts Inventory Tracking System"
        self.DATABASE_URL: str = os.getenv("DATABASE_URL", "sqlite:///./inventory.db")
        self.SECRET_KEY: str = os.getenv("SECRET_KEY") or secrets.token_urlsafe(32)
        self.ALGORITHM: str = os.getenv("ALGORITHM", "HS256")
        self.ACCESS_TOKEN_EXPIRE_MINUTES: int = int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", "480"))
        self.API_BASE_URL: str = os.getenv("API_BASE_URL", "http://127.0.0.1:8000")


settings = Settings()