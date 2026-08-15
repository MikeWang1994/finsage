from finsage import mcp_server
from finsage.mcp_server import (
    analyze_stock, compare_stocks, research_company, screen_stocks, stock_report,
)


def test_five_tools_registered():
    tools = mcp_server.mcp._tool_manager.list_tools()
    names = {t.name for t in tools}
    assert {
        "analyze_stock", "screen_stocks", "stock_report", "compare_stocks",
        "research_company",
    } <= names


def test_research_company_mock():
    out = research_company(symbol="600519", compare_with=["000858"])
    assert out.get("error") is None, out
    assert out["symbol"] == "600519"
    assert out["data_source"] == "mock"
    assert out["analysis"]["symbol"] == "600519"
    assert out["report"]["symbol"] == "600519"
    assert out["comparison"] is not None
    assert len(out["comparison"]["items"]) == 2


def test_compare_stocks_mock():
    out = compare_stocks(symbols=["600519", "000858"])
    assert out.get("error") is None, out
    assert out["data_source"] == "mock"
    assert len(out["items"]) == 2
    assert out["items"][0]["symbol"] in ("600519", "000858")
    assert isinstance(out["conclusion"], str) and out["conclusion"]


def test_analyze_stock_mock():
    out = analyze_stock(query="分析贵州茅台的ROE和毛利率", symbol="600519")
    assert out.get("error") is None, out
    assert out["symbol"] == "600519"
    assert out["data_source"] == "mock"
    assert out["model"] == "mock-1.0"
    assert any(m["name"] == "roe" for m in out["metrics"])


def test_screen_stocks_mock():
    out = screen_stocks(query="低估值高ROE的白酒股", top_n=5)
    assert out.get("error") is None, out
    assert out["data_source"] == "mock"
    assert isinstance(out["candidates"], list)


def test_stock_report_mock():
    out = stock_report(symbol="600519", include_risk=True)
    assert out.get("error") is None, out
    assert out["symbol"] == "600519"
    assert "financials" in out
