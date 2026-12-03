from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Configuración leída de variables de entorno (o de un archivo .env en local)."""

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    env: str = "local"
    database_url: str = "postgresql+asyncpg://omnistay:omnistay@localhost:5432/omnistay"
    redis_url: str = "redis://localhost:6379/0"
    # Solo para local; en pruebas y producción viene del entorno (mínimo 32 caracteres).
    jwt_secret: str = "solo-local-cambiar-en-servidores-0000"  # noqa: S105
    jwt_expires_minutes: int = 30
    cors_origins: list[str] = ["http://localhost:5173"]
    # memory:// en local; redis://... en servidores para compartir el conteo entre workers.
    ratelimit_storage_uri: str = "memory://"
    timezone: str = "America/Mexico_City"


settings = Settings()
