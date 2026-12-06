"""Configuration loader for the Browser Automation Agent.

Loads Stagehand, OpenRouter, and model API credentials
from environment variables.
"""

import os

from dotenv import load_dotenv


def load_config() -> dict[str, str | None]:
    """Load configuration from environment variables.

    Returns:
        dict[str, str | None]: Configuration dictionary with keys:
            - model_api_key: API key for Stagehand's internal LLM
            - openrouter_api_key: OpenRouter API key for agent orchestration
            - openrouter_base_url: OpenRouter API base URL
            - model_name: Default model to use via OpenRouter
    """
    load_dotenv()
    openrouter_api_key = os.getenv("OPENROUTER_API_KEY")
    model_api_key = os.getenv("MODEL_API_KEY")
    return {
        # No MODEL_API_KEY? Stagehand reuses the OpenRouter key instead.
        "model_api_key": model_api_key or openrouter_api_key,
        "stagehand_via_openrouter": "true" if not model_api_key else None,
        "openrouter_api_key": openrouter_api_key,
        "openrouter_base_url": os.getenv(
            "OPENROUTER_BASE_URL", "https://openrouter.ai/api/v1"
        ),
        "model_name": os.getenv("OPENROUTER_MODEL", "openai/gpt-4.1-mini"),
    }


def stagehand_call_options(config: dict[str, str | None]) -> dict:
    """Per-call options for Stagehand's act/observe/extract.

    When Stagehand runs on the OpenRouter key, point its LLM requests at
    OpenRouter's base URL. Otherwise return no options, so Stagehand
    sends them to the provider named in the model (e.g. "openai/...").

    Args:
        config: Configuration dict from load_config().

    Returns:
        dict: Keyword arguments to pass to the Stagehand session call.
    """
    if not config.get("stagehand_via_openrouter"):
        return {}
    return {
        "options": {
            "model": {
                "model_name": config["model_name"],
                "api_key": config["model_api_key"],
                "base_url": config["openrouter_base_url"],
            }
        }
    }
