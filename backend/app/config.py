import os
import re
from urllib.parse import quote_plus
from dotenv import load_dotenv

load_dotenv()


def validate_identifier(value: str, default: str) -> str:
    """
    Allows safe PostgreSQL identifiers from env variables.
    Example: mimic_long, patient_index_full
    """
    if not value:
        return default

    if not re.match(r"^[A-Za-z_][A-Za-z0-9_]*$", value):
        raise ValueError(f"Invalid SQL identifier: {value}")

    return value


class Settings:
    DB_HOST: str = os.getenv("DB_HOST", "127.0.0.1")
    DB_PORT: str = os.getenv("DB_PORT", "5433")
    DB_NAME: str = os.getenv("DB_NAME", "mimiciv")
    DB_USER: str = os.getenv("DB_USER", "mimic")
    DB_PASSWORD: str = os.getenv("DB_PASSWORD", "")

    LONGITUDINAL_SCHEMA: str = validate_identifier(
        os.getenv("LONGITUDINAL_SCHEMA"),
        "mimic_long"
    )

    PATIENT_INDEX_VIEW: str = validate_identifier(
        os.getenv("PATIENT_INDEX_VIEW"),
        "patient_index_full"
    )

    PATIENT_RECORD_VIEW: str = validate_identifier(
        os.getenv("PATIENT_RECORD_VIEW"),
        "patient_record"
    )

    PATIENT_TIMELINE_VIEW: str = validate_identifier(
        os.getenv("PATIENT_TIMELINE_VIEW"),
        "patient_timeline"
    )

    LONGITUDINAL_EVENTS_READABLE_VIEW: str = validate_identifier(
        os.getenv("LONGITUDINAL_EVENTS_READABLE_VIEW"),
        "longitudinal_events_readable"
    )

    HF_HOME: str = os.getenv(
        "HF_HOME",
        "/home/nl-biomed/EHR_Krith/hf_cache"
    )

    HUGGINGFACE_HUB_CACHE: str = os.getenv(
        "HUGGINGFACE_HUB_CACHE",
        "/home/nl-biomed/EHR_Krith/hf_cache/hub"
    )

    TRANSFORMERS_CACHE: str = os.getenv(
        "TRANSFORMERS_CACHE",
        "/home/nl-biomed/EHR_Krith/hf_cache/transformers"
    )

    TORCH_HOME: str = os.getenv(
        "TORCH_HOME",
        "/home/nl-biomed/EHR_Krith/torch_cache"
    )

    EMBEDDING_MODEL_NAME: str = os.getenv(
        "EMBEDDING_MODEL_NAME",
        "sentence-transformers/all-MiniLM-L6-v2"
    )

    EMBEDDING_DEVICE: str = os.getenv("EMBEDDING_DEVICE", "auto")

    EMBEDDING_BATCH_SIZE: int = int(
        os.getenv("EMBEDDING_BATCH_SIZE", "32")
    )

    LLM_PROVIDER: str = os.getenv("LLM_PROVIDER", "ollama")

    OLLAMA_BASE_URL: str = os.getenv(
        "OLLAMA_BASE_URL",
        "http://127.0.0.1:11434"
    )

    OLLAMA_MODEL: str = os.getenv(
        "OLLAMA_MODEL",
        "llama3.1:8b"
    )

    @property
    def database_url(self) -> str:
        password = quote_plus(self.DB_PASSWORD)

        return (
            f"postgresql+psycopg2://{self.DB_USER}:{password}"
            f"@{self.DB_HOST}:{self.DB_PORT}/{self.DB_NAME}"
        )


settings = Settings()