from __future__ import annotations

import os
from dataclasses import dataclass

DEFAULT_BASE_URL = "https://api.sair.foundation/api/public/v1"


@dataclass(frozen=True)
class Settings:
    api_key: str
    base_url: str


def get_settings() -> Settings:
    """Load server settings from the environment.

    Raises RuntimeError if SAIR_API_KEY is not set -- there is no
    application-level credential and no anonymous access for this API.
    """
    api_key = os.environ.get("SAIR_API_KEY")
    if not api_key:
        raise RuntimeError(
            "SAIR_API_KEY is not set. Create a personal API key from your "
            "SAIR account settings (Account settings -> API keys) and "
            "export it, e.g.: export SAIR_API_KEY=sair_<id>_<secret>"
        )
    base_url = os.environ.get("SAIR_BASE_URL", DEFAULT_BASE_URL)
    return Settings(api_key=api_key, base_url=base_url)
