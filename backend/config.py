from pydantic_settings import BaseSettings
from pydantic import field_validator
import json


class Settings(BaseSettings):
    # Base de datos
    database_url: str

    # Redis
    redis_url: str

    # JWT
    jwt_secret_key: str
    jwt_algorithm: str = "HS256"
    access_token_expire_minutes: int = 15
    refresh_token_expire_days: int = 7

    # App
    environment: str = "development"
    cors_origins: list[str] = ["http://localhost:5173"]
    secret_key: str

    # Rate limiting
    rate_limit_per_minute: int = 60
    rate_limit_auth_per_minute: int = 10

    @field_validator("cors_origins", mode="before")
    @classmethod
    def parse_origins(cls, v):
        if isinstance(v, str):
            return json.loads(v)
        return v

    class Config:
        env_file = ".env"
        case_sensitive = False


settings = Settings()
