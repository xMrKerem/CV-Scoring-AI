from pydantic import BaseModel
from typing import List, Dict, Any


class CompetencyScore(BaseModel):
    name: str
    score: float


class AnalyzeResponse(BaseModel):
    status: str
    summary: str
    keywords: List[str]
    competencies: List[CompetencyScore]
    explanations: List[str]
    flags: List[str]
    meta: Dict[str, Any]


class ReportSignal(BaseModel):
    name: str
    score: float


class ReportAnalyzeResponse(BaseModel):
    status: str
    summary: str
    report_type: str
    signals: List[ReportSignal]
    explanations: List[str]
    flags: List[str]
    meta: Dict[str, Any]
