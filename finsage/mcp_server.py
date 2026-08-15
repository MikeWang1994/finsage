import logging
import os

from mcp.server.fastmcp import FastMCP

from .config import get_settings
from .models import (
    AnalyzeRequest, CompareRequest, ResearchRequest, ReportRequest, ScreenRequest,
)
from .providers import get_data_provider, get_llm_provider
from .services import analysis

logging.basicConfig(level=get_settings().log_level)
logger = logging.getLogger("finsage.mcp")

mcp = FastMCP(
    "FinSage",
    instructions=(
        "FinSage 是一组面向 A 股（沪深）的金融分析工具。可用自然语言分析个股、"
        "按条件筛选股票、生成公司简报。数据默认来自离线 mock；配置 "
        "FINSAGE_DATA_PROVIDER=akshare 与 FINSAGE_LLM_PROVIDER=openai 后可接入"
        "真实 A 股行情与 LLM。"
    ),
)


@mcp.tool()
def analyze_stock(query: str, symbol: str | None = None) -> dict:
    """用自然语言分析 A 股标的，返回价格、关键财务与 LLM 生成的简明投资要点。

    Args:
        query: 自然语言请求，例如「分析贵州茅台的 ROE 和毛利率」。
        symbol: 可选，直接指定标的代码或名称，如 600519 / 贵州茅台。
    """
    data = get_data_provider()
    llm = get_llm_provider()
    try:
        resp = analysis.analyze(AnalyzeRequest(query=query, symbol=symbol), data, llm)
    except ValueError as e:
        return {"error": str(e)}
    return resp.model_dump()


@mcp.tool()
def screen_stocks(query: str, top_n: int = 10) -> dict:
    """按自然语言条件筛选 A 股标的，返回按得分排序的候选清单。

    Args:
        query: 自然语言筛选条件，例如「低估值且高 ROE 的白酒股」。
        top_n: 返回前 N 只，默认 10，范围 1-50。
    """
    data = get_data_provider()
    llm = get_llm_provider()
    try:
        resp = analysis.screen(ScreenRequest(query=query, top_n=top_n), data, llm)
    except ValueError as e:
        return {"error": str(e)}
    return resp.model_dump()


@mcp.tool()
def stock_report(symbol: str, include_risk: bool = True) -> dict:
    """生成单只 A 股标的的公司概览与风险点简报。

    Args:
        symbol: 标的代码或名称，例如 600519 / 贵州茅台。
        include_risk: 是否包含风险点，默认 True。
    """
    data = get_data_provider()
    llm = get_llm_provider()
    try:
        resp = analysis.report(
            ReportRequest(symbol=symbol, include_risk=include_risk), data, llm
        )
    except ValueError as e:
        return {"error": str(e)}
    return resp.model_dump()


@mcp.tool()
def compare_stocks(symbols: list[str], metrics: list[str] | None = None) -> dict:
    """横向对比多只 A 股标的的关键指标，并返回 LLM 生成的对比结论。

    Args:
        symbols: 标的代码或名称列表，如 ["600519","000858"]。
        metrics: 可选对比维度(英文key)，默认核心财务指标。
    """
    data = get_data_provider()
    llm = get_llm_provider()
    try:
        resp = analysis.compare(
            CompareRequest(symbols=symbols, metrics=metrics), data, llm
        )
    except ValueError as e:
        return {"error": str(e)}
    return resp.model_dump()


@mcp.tool()
def research_company(
    symbol: str,
    compare_with: list[str] | None = None,
    query: str | None = None,
    include_risk: bool = True,
) -> dict:
    """一句话完成单只 A 股标的的综合研究：分析 + 公司简报 +（可选）同业对比。

    适合 agent 直接调用——内部串联 analyze / report / compare，无需多次往返。

    Args:
        symbol: 标的代码或名称，如 600519 / 贵州茅台。
        compare_with: 可选对比标的列表，如 ["000858"]（五粮液）。
        query: 可选自然语言上下文，用于分析侧重点。
        include_risk: 是否包含风险点，默认 True。
    """
    data = get_data_provider()
    llm = get_llm_provider()
    try:
        resp = analysis.research(
            ResearchRequest(
                symbol=symbol, compare_with=compare_with,
                query=query, include_risk=include_risk,
            ), data, llm,
        )
    except ValueError as e:
        return {"error": str(e)}
    return resp.model_dump()


def main() -> None:
    # 默认 stdio（本地 Claude Desktop 等）；设 FINSAGE_MCP_TRANSPORT=sse 可启用远程传输，
    # 让云端部署的 FinSage 被远程 agent 通过 MCP 协议调用。
    transport = os.getenv("FINSAGE_MCP_TRANSPORT", "stdio").lower()
    if transport in ("sse", "http", "streamable-http"):
        mcp.run(transport="sse")
    else:
        mcp.run()


if __name__ == "__main__":
    main()
