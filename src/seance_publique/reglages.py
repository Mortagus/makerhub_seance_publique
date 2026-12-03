"""Application settings, read from the environment and `.env` (pydantic-settings).

Same names as `.env.example`; a real environment variable wins over `.env`.
"""

from __future__ import annotations

from pathlib import Path

from pydantic import SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict

CHEMIN_TARIFS = Path("config/tarifs.toml")


class Reglages(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    # None: the SDK looks for credentials itself (`ant auth login` profile…).
    # SecretStr keeps the key out of repr() and of the logs.
    anthropic_api_key: SecretStr | None = None
    modele: str = "claude-haiku-5-5"
    plafond_depense_usd: float = 20.0
    data_dir: Path = Path("data")

    def cle_api(self) -> str | None:
        if self.anthropic_api_key is None or not self.anthropic_api_key.get_secret_value():
            return None
        return self.anthropic_api_key.get_secret_value()
