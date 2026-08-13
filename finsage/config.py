from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_prefix="FINSAGE_", env_file=".env", extra="ignore"
    )

    app_name: str = "FinSage"
    debug: bool = False
    log_level: str = "INFO"

    # 数据提供方: mock(离线, 默认) | akshare(真实A股, 需联网)
    data_provider: str = "mock"

    # LLM 提供方: mock(离线, 默认) | openai(OpenAI/DeepSeek 兼容)
    llm_provider: str = "mock"
    llm_api_key: str = ""
    llm_base_url: str = "https://api.openai.com/v1"
    llm_model: str = "gpt-4o-mini"

    # 数据缓存秒数 (akshare 真实源使用)
    data_cache_ttl: int = 300


@lru_cache
def get_settings() -> Settings:
    return Settings()
