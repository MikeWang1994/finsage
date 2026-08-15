from ..data.base import DataProvider
from ..llm.base import LLMProvider
from ..models import (
    AnalyzeRequest, AnalyzeResponse, CompareItem, CompareRequest, CompareResponse,
    MetricPoint,
    ReportRequest, ReportResponse,
    ResearchRequest, ResearchResponse,
    ScreenCandidate, ScreenRequest, ScreenResponse,
)


def analyze(req: AnalyzeRequest, data: DataProvider, llm: LLMProvider) -> AnalyzeResponse:
    params = llm.extract_analysis_params(req.query)
    symbol = params.symbol or req.symbol
    if not symbol:
        raise ValueError("无法确定分析标的，请在 query 中指明股票名称/代码，或使用 symbol 字段。")

    quote = data.get_quote(symbol)
    fin = data.get_financials(symbol)

    metrics: list[MetricPoint] = []
    for key in params.metrics:
        val = getattr(fin, key, None)
        if val is not None:
            metrics.append(MetricPoint(name=key, value=val))
    metrics.append(MetricPoint(name="price", value=quote.price, unit="CNY"))
    metrics.append(MetricPoint(name="change_pct", value=quote.change_pct, unit="%"))

    prompt = _build_analysis_prompt(quote, fin, params)
    text = llm.synthesize(prompt)
    insights = [ln.strip() for ln in text.splitlines() if ln.strip()]
    return AnalyzeResponse(
        symbol=quote.symbol, name=quote.name, period=fin.period,
        metrics=metrics, insights=insights, summary=insights[0] if insights else "",
        data_source=data.name, model=llm.model,
    )


def screen(req: ScreenRequest, data: DataProvider, llm: LLMProvider) -> ScreenResponse:
    params = llm.extract_screen_params(req.query)
    universe = data.get_universe()
    candidates: list[ScreenCandidate] = []
    for m in universe:
        try:
            fin = data.get_financials(m.symbol)
        except Exception:
            continue
        if _pass_filters(fin, params.filters):
            score = _score(fin, params.sort_by)
            candidates.append(ScreenCandidate(
                symbol=m.symbol, name=m.name, score=round(score, 2),
                metrics={
                    "pe": fin.pe, "roe": fin.roe, "pb": fin.pb,
                    "gross_margin": fin.gross_margin, "debt_ratio": fin.debt_ratio,
                },
            ))
    candidates.sort(key=lambda c: c.score, reverse=True)
    candidates = candidates[: req.top_n]
    for c in candidates:
        c.reason = _reason(c, params.sort_by)

    rationale = llm.synthesize(
        f"用户想筛选: {params.narrative}。共命中 {len(candidates)} 只，"
        f"排序依据: {params.sort_by or '综合'}。"
    )
    return ScreenResponse(
        candidates=candidates, rationale=rationale,
        data_source=data.name, model=llm.model,
    )


def report(req: ReportRequest, data: DataProvider, llm: LLMProvider) -> ReportResponse:
    fin = data.get_financials(req.symbol)
    quote = data.get_quote(req.symbol)
    financials = [
        MetricPoint(name="revenue", value=fin.revenue),
        MetricPoint(name="net_profit", value=fin.net_profit),
        MetricPoint(name="gross_margin", value=fin.gross_margin, unit="%"),
        MetricPoint(name="roe", value=fin.roe, unit="%"),
        MetricPoint(name="debt_ratio", value=fin.debt_ratio, unit="%"),
        MetricPoint(name="pe", value=fin.pe),
        MetricPoint(name="pb", value=fin.pb),
    ]
    prompt = (
        f"请基于以下数据为 {fin.name}({fin.symbol}) 写一段公司概览(2-3句)，"
        f"并列出主要风险点(每条一行，以'风险:'开头)：\n"
        f"价格 {quote.price} 营收 {fin.revenue} 净利润 {fin.net_profit} "
        f"毛利率 {fin.gross_margin} ROE {fin.roe} 负债率 {fin.debt_ratio} "
        f"PE {fin.pe} PB {fin.pb}"
    )
    out = llm.synthesize(prompt)
    lines = [ln.strip() for ln in out.splitlines() if ln.strip()]
    overview_lines = [l for l in lines if not l.startswith("风险:")]
    risks = [l.replace("风险:", "").strip() for l in lines if l.startswith("风险:")]
    return ReportResponse(
        symbol=fin.symbol, name=fin.name,
        overview=" ".join(overview_lines),
        financials=financials,
        risks=risks if req.include_risk else [],
        data_source=data.name, model=llm.model,
    )


def compare(req: CompareRequest, data: DataProvider, llm: LLMProvider) -> CompareResponse:
    symbols = list(req.symbols)
    if not symbols and req.query:
        params = llm.extract_compare_params(req.query)
        symbols = params.symbols or symbols
        req_metrics = params.metrics if req.metrics is None else req.metrics
    else:
        req_metrics = req.metrics
    if not symbols:
        raise ValueError("请至少提供一个对比标的（symbols 字段或 query 中指明）。")

    columns: list[str] = list(req_metrics) if req_metrics else [
        "price", "change_pct", "pe", "pb", "roe", "gross_margin", "debt_ratio",
    ]
    items: list[CompareItem] = []
    for sym in symbols:
        try:
            quote = data.get_quote(sym)
            fin = data.get_financials(sym)
        except Exception:
            continue
        m: dict[str, float | str | None] = {}
        for key in columns:
            if key == "price":
                m["price"] = quote.price
            elif key == "change_pct":
                m["change_pct"] = quote.change_pct
            else:
                m[key] = getattr(fin, key, None)
        items.append(CompareItem(
            symbol=quote.symbol, name=quote.name,
            price=quote.price if "price" in columns else None,
            change_pct=quote.change_pct if "change_pct" in columns else None,
            metrics=m,
        ))
    if not items:
        raise ValueError("未能获取任何标的的数据，请检查标的代码是否正确。")

    table = "\n".join(
        f"{it.symbol} {it.name}: " + ", ".join(f"{k}={v}" for k, v in it.metrics.items())
        for it in items
    )
    conclusion = llm.synthesize(
        f"请对比以下 A 股标的并给出一句话结论（谁更优 / 主要风险点）：\n{table}"
    )
    return CompareResponse(
        items=items, metrics_columns=columns, conclusion=conclusion,
        data_source=data.name, model=llm.model,
    )


def research(req: ResearchRequest, data: DataProvider, llm: LLMProvider) -> ResearchResponse:
    """组合工具：一句话完成「分析 + 简报 +（可选）同业对比」的综合研究。

    纯复用 analyze / report / compare，本身不引入新逻辑，是 MCP「agent 编排」的最小落地。
    """
    a = analyze(AnalyzeRequest(query=req.query or f"分析{req.symbol}", symbol=req.symbol), data, llm)
    r = report(ReportRequest(symbol=req.symbol, include_risk=req.include_risk), data, llm)
    comp = None
    if req.compare_with:
        comp = compare(CompareRequest(symbols=[req.symbol, *req.compare_with]), data, llm)
    return ResearchResponse(
        symbol=a.symbol, name=a.name,
        analysis=a, report=r, comparison=comp,
        data_source=data.name, model=llm.model,
    )


def _build_analysis_prompt(quote, fin, params) -> str:
    return (
        f"请基于以下数据，对 {fin.name}({quote.symbol}) 做简明投资分析要点（每条一行）：\n"
        f"最新价: {quote.price} 涨跌幅: {quote.change_pct}%\n"
        f"营收: {fin.revenue} 净利润: {fin.net_profit} 毛利率: {fin.gross_margin}\n"
        f"ROE: {fin.roe} 负债率: {fin.debt_ratio} PE: {fin.pe} PB: {fin.pb}\n"
        f"关注指标: {', '.join(params.metrics)}"
    )


def _pass_filters(fin, filters: dict) -> bool:
    if "pe_max" in filters and (fin.pe is None or fin.pe > filters["pe_max"]):
        return False
    if "roe_min" in filters and (fin.roe is None or fin.roe < filters["roe_min"]):
        return False
    if "pb_max" in filters and (fin.pb is None or fin.pb > filters["pb_max"]):
        return False
    return True


def _score(fin, sort_by: str | None) -> float:
    if sort_by == "roe":
        return float(fin.roe or 0)
    if sort_by == "pe":
        return float(-(fin.pe or 0))  # 越低越好
    if sort_by == "pb":
        return float(-(fin.pb or 0))
    return float((fin.roe or 0) - (fin.debt_ratio or 0))


def _reason(c: ScreenCandidate, sort_by: str | None) -> str:
    return (
        f"PE {c.metrics.get('pe')}, ROE {c.metrics.get('roe')}%, "
        f"按 {sort_by or '综合'} 排序得分 {c.score}。"
    )
