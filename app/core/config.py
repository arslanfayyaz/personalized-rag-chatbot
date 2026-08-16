from typing import Annotated, Any, Literal

from pydantic import BeforeValidator, computed_field
from pydantic_settings import BaseSettings, SettingsConfigDict


def parse_cors(v: Any) -> list[str] | str:
    if isinstance(v, str) and not v.startswith("["):
        return [i.strip() for i in v.split(",")]
    elif isinstance(v, list | str):
        return v
    raise ValueError(v)


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file="./.env",
        env_ignore_empty=True,
        extra="ignore",
    )

    ENVIRONMENT: Literal["dev", "staging", "production"] = "dev"
    BACKEND_CORS_ORIGINS: Annotated[list[str] | str, BeforeValidator(parse_cors)] = "*"

    # --- Database ---
    POSTGRES_SERVER: str
    POSTGRES_PORT: int = 5432
    POSTGRES_USER: str
    POSTGRES_PASSWORD: str = ""
    POSTGRES_DB: str = ""

    @computed_field  # type: ignore[prop-decorator]
    @property
    def SQLALCHEMY_DATABASE_URI(self) -> str:  # noqa: N802
        return (
            f"postgresql://{self.POSTGRES_USER}:{self.POSTGRES_PASSWORD}"
            f"@{self.POSTGRES_SERVER}:{self.POSTGRES_PORT}/{self.POSTGRES_DB}"
        )

    # --- LLM / embeddings ---
    ANTHROPIC_API_KEY: str
    VOYAGE_API_KEY: str
    CHAT_MODEL: str = "claude-sonnet-5"
    EMBEDDING_MODEL: str = "voyage-3"
    EMBEDDING_DIMENSIONS: int = 1024
    TOP_K_CHUNKS: int = 5
    MAX_HISTORY_MESSAGES: int = 10

    # --- Business hours gate ---
    BUSINESS_HOURS_START_HOUR: int = 10
    BUSINESS_HOURS_END_HOUR: int = 19
    BUSINESS_HOURS_TIMEZONE: str = "America/New_York"
    OUT_OF_HOURS_MESSAGE: str = (
        "Thanks for reaching out! Our chatbot is available from 10 AM to 7 PM. "
        "Please leave a message and we'll get back to you during business hours."
    )


settings = Settings()  # type: ignore[call-arg]
