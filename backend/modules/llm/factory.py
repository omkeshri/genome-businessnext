import os
from .base import LLMProvider


_instance: LLMProvider | None = None


def get_llm_provider() -> LLMProvider:
    global _instance
    if _instance is not None:
        return _instance

    provider = os.getenv("LLM_PROVIDER", "anthropic").lower()

    if provider == "anthropic":
        from .anthropic_provider import AnthropicProvider
        _instance = AnthropicProvider()
    elif provider == "openai":
        from .openai_provider import OpenAIProvider
        _instance = OpenAIProvider()
    elif provider == "cli":
        from .cli_provider import CLIProvider
        _instance = CLIProvider()
    else:
        raise ValueError(f"Unknown LLM_PROVIDER: {provider}. Use 'anthropic', 'openai', or 'cli'.")

    return _instance
