from .base import AnalysisParams, CompareParams, LLMProvider, ScreenParams

KNOWN = [
    ("600519", "贵州茅台"), ("000858", "五粮液"), ("601318", "中国平安"),
    ("600036", "招商银行"), ("002594", "比亚迪"), ("600900", "长江电力"),
]


class MockLLM(LLMProvider):
    name = "mock"
    model = "mock-1.0"

    def extract_analysis_params(self, query: str) -> AnalysisParams:
        symbol = None
        for code, name in KNOWN:
            if name in query or code in query:
                symbol = code
                break
        metrics: list[str] = []
        if "毛利" in query:
            metrics.append("gross_margin")
        if "ROE" in query.upper() or "净资产收益率" in query:
            metrics.append("roe")
        if "利润" in query:
            metrics.append("net_profit")
        if "营收" in query or "收入" in query:
            metrics.append("revenue")
        if "负债" in query:
            metrics.append("debt_ratio")
        if not metrics:
            metrics = ["revenue", "net_profit", "roe"]
        period = "2025年报" if ("年报" in query or "去年" in query) else None
        return AnalysisParams(symbol=symbol, metrics=metrics, period=period)

    def extract_screen_params(self, query: str) -> ScreenParams:
        filters: dict = {}
        q = query.lower()
        if "低估值" in query or "低估" in query or "便宜" in query:
            filters["pe_max"] = 15
        if "高roe" in q or "roe" in q:
            filters["roe_min"] = 15
        if "pb" in q and "低" in query:
            filters["pb_max"] = 3
        if "白酒" in query:
            filters["industry"] = "白酒"
        if "银行" in query:
            filters["industry"] = "银行"
        sort_by = "roe" if "roe" in q else None
        return ScreenParams(filters=filters, sort_by=sort_by, narrative=query)

    def synthesize(self, prompt: str) -> str:
        return f"[MockLLM] 基于以下输入生成的模拟分析：\n{prompt[:200]}"

    def extract_compare_params(self, query: str) -> CompareParams:
        symbols = [code for code, name in KNOWN if name in query or code in query]
        metrics: list[str] | None = None
        q = query.lower()
        if "估值" in query or "pe" in q:
            metrics = ["pe", "pb"]
        elif "盈利" in query or "利润" in query:
            metrics = ["revenue", "net_profit", "gross_margin"]
        return CompareParams(symbols=symbols, metrics=metrics)
