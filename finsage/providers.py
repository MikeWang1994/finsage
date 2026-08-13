from functools import lru_cache

from .config import get_settings
from .data.base import DataProvider
from .data.mock import MockProvider
from .llm.base import LLMProvider
from .llm.mock import MockLLM


@lru_cache
def get_data_provider() -> DataProvider:
    s = get_settings()
    if s.data_provider == "akshare":
        from .data.akshare_provider import AkshareProvider

        return AkshareProvider()
    return MockProvider()


@lru_cache
def get_llm_provider() -> LLMProvider:
    s = get_settings()
    if s.llm_provider == "openai":
        from .llm.openai_provider import OpenAIProvider

        return OpenAIProvider(
            api_key=s.llm_api_key, base_url=s.llm_base_url, model=s.llm_model
        )
    return MockLLM()
