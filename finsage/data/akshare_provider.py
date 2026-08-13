from .base import DataProvider, Financials, Quote, SymbolMatch


class AkshareProvider(DataProvider):
    """真实 A 股数据提供方（懒加载 akshare，需联网）。"""

    name = "akshare"

    def __init__(self) -> None:
        try:
            import akshare as ak  # 懒加载：未安装不影响 mock 模式
        except ImportError as e:  # pragma: no cover
            raise RuntimeError("akshare 未安装，请先 `pip install akshare`") from e
        self._ak = ak

    def _resolve(self, symbol: str) -> SymbolMatch:
        try:
            df = self._ak.stock_zh_a_spot_em()
            row = df[df["代码"] == symbol]
            if not row.empty:
                return SymbolMatch(
                    symbol=symbol, name=row.iloc[0]["名称"],
                    exchange="SH" if symbol.startswith("6") else "SZ",
                )
        except Exception:  # pragma: no cover
            pass
        return SymbolMatch(symbol=symbol, name=symbol, exchange=None)

    def get_quote(self, symbol: str) -> Quote:
        df = self._ak.stock_zh_a_spot_em()
        row = df[df["代码"] == symbol]
        if row.empty:  # pragma: no cover
            raise ValueError(f"未找到标的: {symbol}")
        r = row.iloc[0]
        return Quote(
            symbol=symbol, name=r["名称"], price=float(r["最新价"]),
            change_pct=float(r["涨跌幅"]), volume=float(r["成交量"]), as_of="实时",
        )

    def get_financials(self, symbol: str) -> Financials:
        df = self._ak.stock_financial_analysis_indicator(symbol=symbol)
        if df.empty:  # pragma: no cover
            raise ValueError(f"无财务数据: {symbol}")
        last = df.iloc[0]
        return Financials(
            symbol=symbol, name=symbol, period=str(last.get("日期", "")),
            roe=float(last.get("净资产收益率(%)", 0) or 0),
            gross_margin=None, debt_ratio=None, pe=None, pb=None,
        )

    def get_universe(self) -> list[SymbolMatch]:
        df = self._ak.stock_zh_a_spot_em()
        return [
            SymbolMatch(
                symbol=r["代码"], name=r["名称"],
                exchange="SH" if r["代码"].startswith("6") else "SZ",
            )
            for _, r in df.iterrows()
        ]
