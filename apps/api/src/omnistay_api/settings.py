from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    database_url: str = ""
    redis_url: str = "redis://localhost:6379/0"
    jwt_secret: str = "cambiar-en-local"  # noqa: S105  se sobrescribe por variable de entorno
    jwt_expires_minutes: int = 60
    cors_origins: list[str] = ["http://localhost:5173"]


settings = Settings()
