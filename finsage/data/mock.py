import hashlib

from .base import DataProvider, Financials, Quote, SymbolMatch

UNIVERSE = [
    ("600519", "贵州茅台"), ("000858", "五粮液"), ("601318", "中国平安"),
    ("600036", "招商银行"), ("000333", "美的集团"), ("000651", "格力电器"),
    ("600276", "恒瑞医药"), ("002594", "比亚迪"), ("600900", "长江电力"),
    ("601899", "紫金矿业"), ("000001", "平安银行"), ("600030", "中信证券"),
    ("601012", "隆基绿能"), ("600887", "伊利股份"), ("000725", "京东方A"),
    ("601888", "中国中免"), ("600009", "上海机场"), ("000002", "万科A"),
    ("601398", "工商银行"), ("600028", "中国石化"),
]


def _seed(s: str) -> int:
    return int(hashlib.sha256(s.encode()).hexdigest(), 16)


class MockProvider(DataProvider):
    name = "mock"

    def _resolve(self, symbol: str) -> SymbolMatch:
        for code, name in UNIVERSE:
            if symbol in (code, name):
                return SymbolMatch(
                    symbol=code, name=name,
                    exchange="SH" if code.startswith("6") else "SZ",
                )
        return SymbolMatch(symbol=symbol, name=f"{symbol}(模拟)", exchange="MOCK")

    def get_quote(self, symbol: str) -> Quote:
        m = self._resolve(symbol)
        h = _seed(m.symbol)
        price = round(10 + (h % 4000) / 100, 2)
        chg = round(((h >> 8) % 2000) / 100 - 10, 2)
        return Quote(
            symbol=m.symbol, name=m.name, price=price, change_pct=chg,
            volume=round((h % 9_000_000) + 1_000_000), as_of="2026-08-13",
        )

    def get_financials(self, symbol: str) -> Financials:
        m = self._resolve(symbol)
        h = _seed(m.symbol + "fin")
        return Financials(
            symbol=m.symbol, name=m.name, period="2025年报",
            revenue=round((h % 9000 + 1000) * 1e8),
            net_profit=round((h % 2000 + 100) * 1e8),
            gross_margin=round(20 + (h % 600) / 10, 1),
            roe=round(5 + (h % 250) / 10, 1),
            debt_ratio=round(20 + (h % 600) / 10, 1),
            pe=round(8 + (h % 400) / 10, 1),
            pb=round(1 + (h % 90) / 10, 1),
        )

    def get_universe(self) -> list[SymbolMatch]:
        return [
            SymbolMatch(symbol=c, name=n, exchange="SH" if c.startswith("6") else "SZ")
            for c, n in UNIVERSE
        ]
