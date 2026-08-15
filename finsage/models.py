from pydantic import BaseModel, Field


# ---------- 分析 ----------
class AnalyzeRequest(BaseModel):
    query: str = Field(..., min_length=1, description="自然语言分析请求")
    symbol: str | None = Field(None, description="可选：直接指定标的代码/名称")


class MetricPoint(BaseModel):
    name: str
    value: float | str | None = None
    unit: str | None = None


class AnalyzeResponse(BaseModel):
    symbol: str
    name: str
    period: str | None = None
    metrics: list[MetricPoint] = []
    insights: list[str] = []
    summary: str = ""
    data_source: str
    model: str


# ---------- 选股 ----------
class ScreenRequest(BaseModel):
    query: str = Field(..., min_length=1)
    top_n: int = Field(10, ge=1, le=50)


class ScreenCandidate(BaseModel):
    symbol: str
    name: str
    score: float = 0.0
    reason: str = ""
    metrics: dict[str, float | str] = {}


class ScreenResponse(BaseModel):
    candidates: list[ScreenCandidate] = []
    rationale: str = ""
    data_source: str
    model: str


# ---------- 简报 ----------
class ReportRequest(BaseModel):
    symbol: str = Field(..., min_length=1)
    include_risk: bool = True


class ReportResponse(BaseModel):
    symbol: str
    name: str
    overview: str = ""
    financials: list[MetricPoint] = []
    risks: list[str] = []
    data_source: str
    model: str


# ---------- 对比 ----------
class CompareRequest(BaseModel):
    symbols: list[str] = Field(..., min_length=1, description="待对比的标的代码/名称列表")
    metrics: list[str] | None = Field(None, description="对比维度(英文key)，默认核心财务指标")
    query: str | None = Field(None, description="可选自然语言，用于 LLM 辅助解析维度")


class CompareItem(BaseModel):
    symbol: str
    name: str
    price: float | None = None
    change_pct: float | None = None
    metrics: dict[str, float | str | None] = {}


class CompareResponse(BaseModel):
    items: list[CompareItem] = []
    metrics_columns: list[str] = []
    conclusion: str = ""
    data_source: str
    model: str


# ---------- 综合研究（组合工具，串联 analyze + report + compare） ----------
class ResearchRequest(BaseModel):
    symbol: str = Field(..., min_length=1, description="标的代码或名称，例如 600519 / 贵州茅台")
    query: str | None = Field(None, description="可选自然语言上下文，用于分析侧重点")
    compare_with: list[str] | None = Field(
        None, description="可选：对比标的列表(代码/名称)，如 [\"000858\"]"
    )
    include_risk: bool = True


class ResearchResponse(BaseModel):
    symbol: str
    name: str
    analysis: AnalyzeResponse | None = None
    report: ReportResponse | None = None
    comparison: CompareResponse | None = None
    data_source: str
    model: str


# ---------- 元信息 ----------
class HealthResponse(BaseModel):
    status: str
    version: str
    data_provider: str
    llm_provider: str
