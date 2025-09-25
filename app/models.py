from __future__ import annotations

from typing import Any, Dict, List, Literal, Optional

from pydantic import BaseModel, Field


ChartType = Literal["line", "bar", "pie", "histogram"]


class QueryRequest(BaseModel):
    question: str = Field(..., min_length=3)
    chart_preference: Optional[ChartType] = None
    max_rows: Optional[int] = Field(default=None, ge=1, le=10000)


class TableResult(BaseModel):
    name: str
    columns: List[str]
    rows: List[List[Any]]


class ChartSeries(BaseModel):
    name: str
    data: List[Optional[float]]


class ChartDataLineBar(BaseModel):
    labels: List[str]
    series: List[ChartSeries]


class ChartDataPie(BaseModel):
    labels: List[str]
    series: List[float]


class ChartDataHistogram(BaseModel):
    bins: List[str]
    counts: List[int]


class ChartSpec(BaseModel):
    type: ChartType
    data: Dict[str, Any]


class QueryResponse(BaseModel):
    answer: str
    tables: List[TableResult]
    charts: List[ChartSpec]
    generated_sql: str
    explanation: str
    warnings: List[str] = []


class ValidateSQLRequest(BaseModel):
    sql: str


class ValidateSQLResponse(BaseModel):
    is_safe: bool
    reason: str
    normalized_sql: str


