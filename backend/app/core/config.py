from pathlib import Path

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict
from sqlalchemy import URL

PROJECT_ROOT = Path(__file__).resolve().parents[3]


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=PROJECT_ROOT / ".env", extra="ignore")

    postgres_user: str
    postgres_password: str
    postgres_db: str
    postgres_host: str = "localhost"
    postgres_port: int = 5433

    jwt_secret: str = Field(min_length=32)
    access_token_minutes: int = 15
    refresh_token_days: int = 7
    cookie_secure: bool = False
    password_reset_minutes: int = 30

    website_url: str = "http://localhost:5173"  # used in links inside emails
    smtp_host: str = "127.0.0.1"
    smtp_port: int = 1025
    smtp_tls: bool = False
    smtp_user: str = ""
    smtp_password: str = ""
    email_from: str = "EnterpriseIQ <no-reply@enterpriseiq.example>"

    storage_folder: Path = PROJECT_ROOT / "storage"
    max_upload_mb: int = 20
    max_documents: int = 500  # for each organization
    chunk_size: int = 800  # characters
    chunk_overlap: int = 120

    embedding_model: str = "sentence-transformers/all-MiniLM-L6-v2"
    models_folder: Path = PROJECT_ROOT / "models_cache"

    # Passages are sent to this address, so keep it on a computer you trust.
    ollama_url: str = "http://127.0.0.1:11434"
    chat_model: str = "granite4.1:8b"
    answer_passages: int = 5

    @property
    def index_version(self) -> str:
        """Describes how vectors are made. When it changes, old documents need a reindex."""
        return f"{self.embedding_model}, {self.chunk_size}/{self.chunk_overlap}, title"

    @property
    def database_url(self) -> URL:
        return URL.create(
            "postgresql+psycopg",
            username=self.postgres_user,
            password=self.postgres_password,
            host=self.postgres_host,
            port=self.postgres_port,
            database=self.postgres_db,
        )


settings = Settings()
