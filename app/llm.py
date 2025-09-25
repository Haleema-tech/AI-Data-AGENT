from __future__ import annotations

import os
from typing import Any, Dict, List


MOCK_MODE = os.getenv("LLM_MOCK", "1") == "1"


async def generate_sql_from_nl(question: str, schema: Dict[str, Any]) -> str:
    """Stub: generate safe SQL from a natural language question.

    In production, call your LLM here (OpenAI, etc.) with a system prompt
    that enforces read-only, parameterized queries and returns a single SQL
    statement. For demo/testing, we return a canned SQL based on keywords.
    """
    if MOCK_MODE:
        q = question.lower()
        if "revenue" in q or "amount" in q:
            return (
                "SELECT substr(order_date,1,7) as month, trim(category) as category, "
                "SUM(amount) as revenue FROM orders GROUP BY 1,2 ORDER BY 1"
            )
        return "SELECT * FROM orders LIMIT 50"

    # Example skeleton for real LLM call (pseudo-code):
    # import openai
    # client = openai.AsyncOpenAI(api_key=os.getenv("OPENAI_API_KEY"))
    # system_prompt = """
    # You are a SQL generator. Rules:
    # - Only SELECT/CTE queries.
    # - No DDL/DML.
    # - Use explicit column names based on provided schema.
    # - Limit to 1000 rows unless requested fewer.
    # - Return ONLY the SQL without commentary.
    # Schema:
    # {schema}
    # """
    # resp = await client.chat.completions.create(model="gpt-4o", messages=[
    #   {"role":"system","content":system_prompt},
    #   {"role":"user","content":question}
    # ])
    # sql = resp.choices[0].message.content.strip()
    # return sql
    raise NotImplementedError("Configure LLM provider or enable LLM_MOCK=1")


async def explain_sql(sql: str, schema: Dict[str, Any]) -> str:
    if MOCK_MODE:
        return "Aggregates and groups data based on detected intent; limited to read-only SELECT."
    raise NotImplementedError


async def summarize_results(rows: List[List[Any]], columns: List[str]) -> str:
    if MOCK_MODE:
        return "Here are the summarized results based on your question."
    raise NotImplementedError


