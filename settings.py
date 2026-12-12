from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    DATABASE_URL: str

    MONGO_URI: str | None = None
    MONGO_DB: str | None = None
    MONGO_COLLECTION: str | None = None

    PAGE_SIZE: int = 3

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )


settings = Settings()