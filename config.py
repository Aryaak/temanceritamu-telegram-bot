from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import SecretStr

class Settings(BaseSettings):
    BOT_TOKEN: SecretStr
    DB_HOST: str
    DB_PORT: int
    DB_USER: str
    DB_PASSWORD: str
    DB_NAME: str
    REDIS_URL: str = ""
    USE_REDIS: bool = True
    ADMIN_ID: int
    ENABLE_MATCH_COOLDOWN: bool = True

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")

config = Settings()
