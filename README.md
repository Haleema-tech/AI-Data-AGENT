## AI Data Agent Backend (FastAPI)

Production-ready scaffold for an AI data agent that turns natural language questions into safe SQL, executes against a SQL database, cleans results, and returns tabular and chart metadata suitable for frontends.

### Features
- FastAPI (async) with `/api/query` and `/api/validate_sql`
- SQL safety layer: blocks DDL/DML, only SELECT/CTE, parameterized execution, timeout+row limits
- Schema discovery (SQLite PRAGMA or information_schema) + sampling
- Data cleaning: column normalization, trimming, numeric/date coercion, missing value handling
- LLM integration stubs (mocked by default): SQL generation, explanation, summarization
- Chart suggestions: line/bar/pie/histogram heuristics
- SQLite demo DB with seed script; configurable to Postgres

### Environment Variables
- `DB_URL` (default `sqlite+aiosqlite:///./data/demo.db`)
- `MAX_ROWS` (default `1000`)
- `QUERY_TIMEOUT` seconds (default `30`)
- `LLM_MOCK` set `1` to use mock LLM (default `1`)
- `OPENAI_API_KEY` or provider-specific key (only if you wire a real LLM)

### Install & Run (Local)
```bash
python -m venv .venv && . .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

The server seeds a demo SQLite DB on startup. Visit `http://localhost:8000/docs`.

### Docker
```bash
docker build -t ai-data-agent .
docker run -p 8000:8000 -e DB_URL=sqlite+aiosqlite:///./data/demo.db ai-data-agent
```

Or with docker-compose:
```bash
docker-compose up --build
```

### Endpoints
- `POST /api/query`
  - Request:
    ```json
    {
      "question": "Show monthly revenue last 12 months for product categories A and B",
      "chart_preference": "line",
      "max_rows": 500
    }
    ```
  - Response (example):
    ```json
    {
      "answer": "Monthly revenue for categories A and B is shown below...",
      "tables": [{ "name":"result", "columns":["month","category","revenue"], "rows":[["2024-01","A",12345]] }],
      "charts": [{ "type":"line", "data":{ "labels":["2024-01"], "series":[ {"name":"A","data":[12345]} ] } }],
      "generated_sql": "SELECT ...",
      "explanation": "Aggregated by month. Note: category column had trailing spaces and was cleaned.",
      "warnings": []
    }
    ```

- `POST /api/validate_sql`
  - Request: `{ "sql": "SELECT * FROM orders LIMIT 1" }`
  - Response: `{ "is_safe": true, "reason": "OK", "normalized_sql": "SELECT * FROM orders LIMIT 1" }`

### Switching to Postgres
Set `DB_URL=postgresql+asyncpg://user:pass@host:5432/dbname` and install `asyncpg`.

### Developer Checklist (what still needs production hardening)
- Real LLM provider integration and prompts; rotate secrets via env
- Authn/z and rate limiting; request size limits
- Query caching and persistence of histories
- Better type inference and locale-aware number/date parsing
- Robust observability (structured logs, tracing)
- Comprehensive unit/integration tests and CI

### Example Flow
1. Frontend sends natural question to `/api/query`.
2. Backend discovers schema, calls LLM stub to generate SQL.
3. SQL is sanitized and executed safely with limits.
4. Data is cleaned; chart suggestions and summaries are produced.
5. Response includes natural-language answer, tables, charts, sql, explanation, warnings.


