import logging

from contextlib import asynccontextmanager

from fastapi import FastAPI

from .api.routes import router
from .config import get_settings
from .providers import get_data_provider, get_llm_provider

logging.basicConfig(level=get_settings().log_level)
logger = logging.getLogger("finsage")


@asynccontextmanager
async def lifespan(app: FastAPI):
    # 预热 provider（真实模式下可在此校验依赖/连通性）
    get_data_provider()
    get_llm_provider()
    logger.info("FinSage started")
    yield


app = FastAPI(
    title="FinSage",
    version="0.1.0",
    description="AI 金融分析后端 API：自然语言 -> A股数据 -> LLM 结构化洞察/选股/简报。",
    lifespan=lifespan,
)
app.include_router(router)


@app.get("/health", tags=["meta"])
def health():
    return {
        "status": "ok",
        "version": "0.1.0",
        "data_provider": get_data_provider().name,
        "llm_provider": get_llm_provider().name,
    }
