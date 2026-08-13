import json

from .base import AnalysisParams, CompareParams, LLMProvider, ScreenParams

_SYS_ANALYSIS = (
    "你是金融分析参数提取器。从用户查询中提取：标的代码/名称 symbol、"
    "关注的指标(英文key列表, 如 revenue/net_profit/roe/gross_margin/debt_ratio/pe/pb) "
    "metrics、报告期 period。仅输出 JSON: {\"symbol\":null,\"metrics\":[],\"period\":null}。"
)
_SYS_SCREEN = (
    "你是选股参数提取器。从用户查询中提取筛选条件 filters(如 pe_max, roe_min, pb_max, "
    "industry) 与排序字段 sort_by(如 roe/pe/pb)。仅输出 JSON: "
    "{\"filters\":{},\"sort_by\":null,\"narrative\":\"\"}。"
)

_SYS_COMPARE = (
    "你是金融对比参数提取器。从用户查询中提取：待对比标的代码/名称列表 symbols、"
    "对比维度 metrics(英文key列表, 如 revenue/roe/pe/pb/gross_margin/debt_ratio)。"
    "仅输出 JSON: {\"symbols\":[],\"metrics\":null}。"
)


class OpenAIProvider(LLMProvider):
    """OpenAI / DeepSeek 兼容端点的 LLM 提供方（懒加载 openai SDK）。"""

    def __init__(self, api_key: str, base_url: str, model: str) -> None:
        try:
            from openai import OpenAI
        except ImportError as e:  # pragma: no cover
            raise RuntimeError("openai 未安装，请先 `pip install openai`") from e
        self.model = model
        self._client = OpenAI(api_key=api_key, base_url=base_url)

    def _chat_json(self, system: str, user: str, schema):
        resp = self._client.chat.completions.create(
            model=self.model,
            messages=[
                {"role": "system", "content": system},
                {"role": "user", "content": user},
            ],
            response_format={"type": "json_object"},
            temperature=0.2,
        )
        return schema(**json.loads(resp.choices[0].message.content))

    def extract_analysis_params(self, query: str) -> AnalysisParams:
        return self._chat_json(_SYS_ANALYSIS, query, AnalysisParams)

    def extract_screen_params(self, query: str) -> ScreenParams:
        return self._chat_json(_SYS_SCREEN, query, ScreenParams)

    def extract_compare_params(self, query: str) -> CompareParams:
        return self._chat_json(_SYS_COMPARE, query, CompareParams)

    def synthesize(self, prompt: str) -> str:
        resp = self._client.chat.completions.create(
            model=self.model,
            messages=[{"role": "user", "content": prompt}],
            temperature=0.5,
        )
        return resp.choices[0].message.content or ""
