from pydantic_settings import BaseSettings, SettingsConfigDict  # ty: ignore[unresolved-import]


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env")

    DATABASE_URL: str
    SECRET_KEY: str
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 5
    REFRESH_TOKEN_EXPIRE_HOURS: int = 4


settings = Settings()