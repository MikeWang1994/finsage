import logging

from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from .api.routes import router
from .config import get_settings
from .providers import get_data_provider, get_llm_provider

logging.basicConfig(level=get_settings().log_level)
logger = logging.getLogger("finsage")

# 演示页需跨域调用 REST API。开发/演示期放开全部来源；
# 生产部署可改为具体前端域名白名单（环境变量 FINSAGE_CORS_ORIGINS）。
CORS_ORIGINS = get_settings().cors_origins if hasattr(get_settings(), "cors_origins") else ["*"]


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
app.add_middleware(
    CORSMiddleware,
    allow_origins=CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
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
