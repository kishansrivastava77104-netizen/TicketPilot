import os
from pathlib import Path

from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent
load_dotenv(BASE_DIR / ".env")
load_dotenv(BASE_DIR.parent / ".env")

TICKETS_FILE = BASE_DIR / "tickets.json"

PROVIDER_URLS = {
    "OPENAI_API_KEY": None,
    "GROQ_API_KEY": "https://api.groq.com/openai/v1",
    "GEMINI_API_KEY": "https://generativelanguage.googleapis.com/v1beta/openai/",
    "OPENROUTER_API_KEY": "https://openrouter.ai/api/v1",
    "ANTHROPIC_API_KEY": "https://api.anthropic.com/v1/",
}


PLACEHOLDERS = {"your_api_key_here", "your_model_name_here"}


class ConfigError(Exception):
    pass


def _clean_env(name: str) -> str:
    val = (os.getenv(name) or "").strip()
    return "" if val in PLACEHOLDERS else val


def get_settings() -> dict:
    api_key = _clean_env("LLM_API_KEY")
    base_url = _clean_env("LLM_BASE_URL") or None

    if not api_key:
        for env_name, default_url in PROVIDER_URLS.items():
            val = _clean_env(env_name)
            if val:
                api_key = val
                base_url = base_url or default_url
                break

    model = _clean_env("LLM_MODEL")

    if not api_key:
        raise ConfigError("API key not found. Copy .env.example to .env and set LLM_API_KEY.")
    if not model:
        raise ConfigError("LLM_MODEL is missing or still set to the placeholder in .env.")

    raw_rounds = _clean_env("MAX_TOOL_ROUNDS") or "5"
    try:
        max_rounds = int(raw_rounds)
    except ValueError:
        raise ConfigError("MAX_TOOL_ROUNDS must be an integer.")
    if max_rounds < 1:
        raise ConfigError("MAX_TOOL_ROUNDS must be at least 1.")

    return {
        "api_key": api_key,
        "base_url": base_url,
        "model": model,
        "max_rounds": max_rounds,
    }
