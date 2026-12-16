from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    app_name: str = "Docstruct QA"
    debug: bool = False
    database_url: str
    collection_name: str
    google_api_key: str
    redis_url: str = "redis://localhost:6379/0"
    secret_key: str

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8"
    )

settings = Settings()