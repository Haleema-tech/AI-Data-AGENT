from __future__ import annotations

import json
import logging
import os
from typing import Any, Dict, List

from fastapi import Depends, FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from starlette.requests import Request
from starlette.responses import JSONResponse

from .db import get_connection, init_sqlite_demo_db
from .llm_integration import explain_sql, generate_sql_from_nl, summarize_results
from .models import (
    QueryRequest,
    QueryResponse,
    TableResult,
    ChartSpec,
    ValidateSQLRequest,
    ValidateSQLResponse,
)
from .sql_utils import discover_schema, execute_safe_sql, sanitize_sql, suggest_charts


logger = logging.getLogger("ai-data-agent")
logging.basicConfig(level=os.getenv("LOG_LEVEL", "INFO"))

MAX_ROWS_DEFAULT = int(os.getenv("MAX_ROWS", "1000"))
QUERY_TIMEOUT_DEFAULT = int(os.getenv("QUERY_TIMEOUT", "30"))

app = FastAPI(title="AI Data Agent", version="0.1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.on_event("startup")
async def on_startup() -> None:
    await init_sqlite_demo_db()


@app.exception_handler(Exception)
async def generic_exception_handler(request: Request, exc: Exception):  # noqa: ANN001
    logger.exception("Unhandled error: %s", exc)
    return JSONResponse(status_code=500, content={"detail": "Internal server error"})


@app.post("/api/query", response_model=QueryResponse)
async def run_query(payload: QueryRequest, conn=Depends(get_connection)):
    max_rows = payload.max_rows or MAX_ROWS_DEFAULT
    warnings: List[str] = []
    # Get schema for LLM
    schema = await discover_schema(conn)
    sql = await generate_sql_from_nl(payload.question, schema)
    try:
        normalized_sql = sanitize_sql(sql)
    except ValueError as e:
        raise HTTPException(status_code=403, detail=str(e)) from e

    columns, rows = await execute_safe_sql(
        conn,
        normalized_sql,
        max_rows=max_rows,
        timeout_seconds=QUERY_TIMEOUT_DEFAULT,
    )

    if len(rows) >= max_rows:
        warnings.append("truncated rows due to max_rows limit")

    charts = suggest_charts(columns, rows)
    if payload.chart_preference and charts:
        charts = [c for c in charts if c["type"] == payload.chart_preference] or charts

    answer = await summarize_results(rows, columns)
    explanation = await explain_sql(normalized_sql, schema)

    table = TableResult(name="result", columns=list(columns), rows=list(rows))
    chart_specs = [ChartSpec(type=c["type"], data=c["data"]) for c in charts]

    return QueryResponse(
        answer=answer,
        tables=[table],
        charts=chart_specs,
        generated_sql=normalized_sql,
        explanation=explanation,
        warnings=warnings,
    )


@app.post("/api/validate_sql", response_model=ValidateSQLResponse)
async def validate_sql(payload: ValidateSQLRequest):
    try:
        normalized = sanitize_sql(payload.sql)
        return ValidateSQLResponse(is_safe=True, reason="OK", normalized_sql=normalized)
    except ValueError as e:
        return ValidateSQLResponse(is_safe=False, reason=str(e), normalized_sql="")


