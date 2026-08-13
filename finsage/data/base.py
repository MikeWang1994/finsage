from abc import ABC, abstractmethod

from pydantic import BaseModel


class Quote(BaseModel):
    symbol: str
    name: str
    price: float
    change_pct: float
    volume: float
    currency: str = "CNY"
    as_of: str | None = None


class Financials(BaseModel):
    symbol: str
    name: str
    period: str
    revenue: float | None = None
    net_profit: float | None = None
    gross_margin: float | None = None
    roe: float | None = None
    debt_ratio: float | None = None
    pe: float | None = None
    pb: float | None = None


class SymbolMatch(BaseModel):
    symbol: str
    name: str
    exchange: str | None = None


class DataProvider(ABC):
    """数据提供方抽象。mock 离线可用，akshare 提供真实 A 股数据。"""

    name: str = "base"

    @abstractmethod
    def get_quote(self, symbol: str) -> Quote: ...

    @abstractmethod
    def get_financials(self, symbol: str) -> Financials: ...

    @abstractmethod
    def get_universe(self) -> list[SymbolMatch]:
        """返回可筛选的标的池。"""
