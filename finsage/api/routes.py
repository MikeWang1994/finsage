from fastapi import APIRouter, Depends, HTTPException

from ..data.base import DataProvider
from ..llm.base import LLMProvider
from ..models import (
    AnalyzeRequest, AnalyzeResponse,
    CompareRequest, CompareResponse,
    ReportRequest, ReportResponse,
    ResearchRequest, ResearchResponse,
    ScreenRequest, ScreenResponse,
)
from ..providers import get_data_provider, get_llm_provider
from ..services import analysis

router = APIRouter(prefix="/api/v1", tags=["finance"])


@router.post("/analyze", response_model=AnalyzeResponse)
def analyze_endpoint(
    req: AnalyzeRequest,
    data: DataProvider = Depends(get_data_provider),
    llm: LLMProvider = Depends(get_llm_provider),
):
    try:
        return analysis.analyze(req, data, llm)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.post("/screen", response_model=ScreenResponse)
def screen_endpoint(
    req: ScreenRequest,
    data: DataProvider = Depends(get_data_provider),
    llm: LLMProvider = Depends(get_llm_provider),
):
    try:
        return analysis.screen(req, data, llm)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.post("/report", response_model=ReportResponse)
def report_endpoint(
    req: ReportRequest,
    data: DataProvider = Depends(get_data_provider),
    llm: LLMProvider = Depends(get_llm_provider),
):
    try:
        return analysis.report(req, data, llm)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.post("/compare", response_model=CompareResponse)
def compare_endpoint(
    req: CompareRequest,
    data: DataProvider = Depends(get_data_provider),
    llm: LLMProvider = Depends(get_llm_provider),
):
    try:
        return analysis.compare(req, data, llm)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.post("/research", response_model=ResearchResponse)
def research_endpoint(
    req: ResearchRequest,
    data: DataProvider = Depends(get_data_provider),
    llm: LLMProvider = Depends(get_llm_provider),
):
    try:
        return analysis.research(req, data, llm)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
