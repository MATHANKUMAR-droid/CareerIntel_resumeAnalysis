import os
<<<<<<< HEAD
from dotenv import load_dotenv

load_dotenv()


def _get_bool_env(name: str, default: bool = False) -> bool:
    value = os.getenv(name)

    if value is None:
        return default

    return value.strip().lower() in {"true", "1", "yes", "on"}


EMBEDDING_MODEL = os.getenv("EMBEDDING_MODEL") or None

DUPLICATE_SIMILARITY_THRESHOLD = os.getenv(
    "DUPLICATE_SIMILARITY_THRESHOLD"
) or None

MOCK_MODE = _get_bool_env("MOCK_MODE", default=False)
=======
from dataclasses import dataclass
from pathlib import Path
try:
    from dotenv import load_dotenv
    load_dotenv()
except Exception:
    pass
@dataclass
class Settings:
    database_url: str | None = os.getenv('DATABASE_URL')
    llm_provider: str = os.getenv('LLM_PROVIDER', 'none').lower()
    llm_model: str | None = os.getenv('LLM_MODEL')
    anthropic_api_key: str | None = os.getenv('ANTHROPIC_API_KEY')
    openai_api_key: str | None = os.getenv('OPENAI_API_KEY')
    upload_limit_mb: int = int(os.getenv('UPLOAD_LIMIT_MB', '10'))
settings = Settings()
>>>>>>> 1cbaf08a5854947ec07ec191ee8567bc8684fbfe
