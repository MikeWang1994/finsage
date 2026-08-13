from abc import ABC, abstractmethod

from pydantic import BaseModel


class AnalysisParams(BaseModel):
    symbol: str | None = None
    metrics: list[str] = []
    period: str | None = None
    intent: str = "analyze"


class ScreenParams(BaseModel):
    filters: dict = {}
    sort_by: str | None = None
    narrative: str = ""


class CompareParams(BaseModel):
    symbols: list[str] = []
    metrics: list[str] | None = None


class LLMProvider(ABC):
    """LLM 提供方抽象：负责意图/参数提取与文本合成。"""

    name: str = "base"
    model: str = "base"

    @abstractmethod
    def extract_analysis_params(self, query: str) -> AnalysisParams: ...

    @abstractmethod
    def extract_screen_params(self, query: str) -> ScreenParams: ...

    @abstractmethod
    def extract_compare_params(self, query: str) -> CompareParams: ...

    @abstractmethod
    def synthesize(self, prompt: str) -> str: ...
